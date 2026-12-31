"""Offline campaign controller. The host launches accepted stages and supplies evidence."""
import argparse
from copy import deepcopy
import json
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import board
import policy
import workflows

REVIEW = {"challenge", "review", "second-review"}
ACTIONS = {
    "worker.failed": "Inspect evidence and fence the old attempt before retry",
    "strategy.exhausted": "Request independent diagnosis and a different approach",
    "review.blocked": "Resolve the review before starting unrelated work",
    "dependency.resolved": "Recompute eligible work",
    "proof.breakthrough": "Record a lesson for independent validation",
    "resource.pressure": "Pause new dispatch and inspect live jobs",
    "resource.clear": "Recompute capacity",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def emit(data, kind, item="", **fields):
    events = data["control"]["events"]
    events.append(dict(seq=len(events) + 1, at=board.utc(), kind=kind, item=item, **fields))


def capacity(data):
    camp = data["campaign"]
    return camp.get("cap", policy.limits(camp)) - sum(
        not a.get("stopped_at") for a in data["agents"].values())


def ready(data, key):
    items = data["items"]
    i = items[key]
    ctl = data["control"]
    run = ctl["runs"].get(key, {})
    if run.get("active") or run.get("paused") or ctl.get("pressure"):
        return False
    if i["status"] != "todo" and not (run and i["status"] in ("in_progress", "in_review")):
        return False
    if any(items[d]["status"] != "done" for d in i.get("depends_on", [])):
        return False
    for other, j in items.items():
        if other == key or j["repo"] != i["repo"] or j["status"] not in policy.ACTIVE:
            continue
        if policy.overlaps(i.get("paths", []), j.get("paths", [])):
            return False
    return len(run.get("passed", [])) < len(run.get("pipeline", [None]))


def snapshot(data, skills):
    ctl = data["control"]
    eligible = {}
    for key, i in data["items"].items():
        if ready(data, key):
            run = ctl["runs"].get(key, {})
            stages = run.get("pipeline") or workflows.compose(i, skills)
            eligible[key] = dict(stage=stages[len(run.get("passed", []))], pipeline=stages)
    return dict(revision=policy.digest([data, skills]), free=capacity(data), eligible=eligible,
                items=data["items"], agents=data["agents"], skills=skills,
                transfers=workflows.matches(data), recent=ctl["events"][-20:])


def schedule(data, skills, workers, accepts=None):
    """Greedy dry run. Review first, then user priority, then inventory order."""
    view = snapshot(data, skills)
    trial = deepcopy(data)
    orders = []
    def rank(key):
        stage = view["eligible"][key]["stage"]
        return (stage not in REVIEW, -data["items"][key].get("priority", 0))
    for key in sorted(view["eligible"], key=rank):
        if not capacity(trial):
            break
        for worker in workers:
            order = dict(item=key, worker=worker, stage=view["eligible"][key]["stage"])
            if accepts and not accepts(trial, order):
                continue
            candidate = deepcopy(trial)
            try:
                dispatch(candidate, dict(revision=policy.digest([trial, skills]), orders=[order]), skills)
            except ValueError:
                continue
            orders.append(order)
            trial = candidate
            break
    return dict(revision=view["revision"], orders=orders)


def dispatch(data, proposal, skills):
    view = snapshot(data, skills)
    require(proposal["revision"] == view["revision"], "stale proposal")
    orders = proposal["orders"]
    require(isinstance(orders, list) and len(orders) <= capacity(data), "capacity exceeded")
    for order in orders:
        key, name = order["item"], order["worker"]
        require(isinstance(name, str) and name.strip() == name and name, "invalid worker")
        require(set(order) == {"item", "worker", "stage"}, "unexpected order fields")
        require(ready(data, key), "item blocked, occupied or conflicting")
        stage = view["eligible"][key]["stage"]
        require(order["stage"] == stage, "wrong stage")
        actor = policy.identity(name)
        for who, a in data["agents"].items():
            if policy.identity(who) == actor:
                require(who == name and a.get("stopped_at") and a["role"] != "auditor",
                        "worker unavailable")
        i = data["items"][key]
        run = data["control"]["runs"].setdefault(key, dict(
            pipeline=view["eligible"][key]["pipeline"], passed=[], attempts=[]))
        require(run["pipeline"] == workflows.compose(i, skills) and
                run.setdefault("skills", skills) == skills, "workflow changed; reopen item")
        past = run["attempts"]
        if stage in REVIEW:
            require(actor not in policy.builders(i) and all(
                actor != policy.identity(p["worker"]) for p in past), "independent review required")
        elif stage != "reflect":
            require(all(actor != policy.identity(p["worker"]) for p in past
                        if p["stage"] in REVIEW), "reviewer cannot implement")
        stamp = board.utc()
        if stage == "implement":
            i["agent"] = name
        if stage == "review":
            i["reviewer"] = name
        data["repos"][i["repo"]]["updated_at"] = stamp
        i.setdefault("started_at", stamp)
        i.update(status="in_review" if stage in ("review", "second-review", "reflect")
                 else "in_progress", updated_at=stamp)
        job = dict(item=key, worker=name, stage=stage, token=uuid4().hex)
        run["active"] = job
        past.append(job)
        data["agents"][name] = dict(item=key, repo=i["repo"], role=stage, doing=stage,
                                    started_at=stamp, updated_at=stamp)
        emit(data, "stage.assigned", **job)
    emit(data, "schedule.accepted", count=len(orders))


def finish(data, key, token, evidence, fail):
    run = data["control"]["runs"][key]
    job = run.get("active")
    require(job and job["token"] == token, "obsolete attempt")
    receipt = data["control"].get("receipts", {}).get(token)
    if not fail and token in data["control"].get("bindings", {}):
        require(receipt, "missing launch receipt")
    if receipt:
        require(not receipt.get("pending"), "resolve pending host action first")
        allowed = ("completed", "failed", "stopped") if fail else ("completed",)
        require(receipt["state"] in allowed, "fence or collect the session first")
    require(policy.link(evidence), "need https evidence")
    a = data["agents"][job["worker"]]
    require(a["item"] == key, "changed ownership")
    a["stopped_at"] = board.utc()
    run.pop("active")
    if fail:
        run["paused"] = True
    else:
        run["passed"].append(dict(**job, evidence=evidence))
    emit(data, "worker.failed" if fail else "stage.passed", **job, evidence=evidence)


def reconcile(data, observations):
    """Read-only. Unknown liveness is never evidence of a dead session."""
    results = {}
    for key, run in data["control"]["runs"].items():
        job = run.get("active")
        if not job:
            if (len(run["passed"]) == len(run["pipeline"]) and
                    data["items"][key]["status"] != "done"):
                job = run["passed"][-1]
            else:
                continue
        obs = observations.get(job["token"], {})
        status = obs.get("session", "unknown")
        action = {"live": "adopt", "stopped": "inspect before retry",
                  "completed": "collect missing evidence", "paused": "confirm before resume",
                  "failed": "inspect failure and fence before retry"}.get(status, "check host")
        if obs.get("jobs"):
            action = "wait for jobs"
        if obs.get("repo"):
            def git(*args):
                return subprocess.run(["git", "-C", obs["repo"], *args],
                                      capture_output=True, timeout=10, text=True)
            def resolve(ref):
                r = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
                return r.stdout.strip() if not r.returncode else None
            source, target = resolve(obs["source"]), resolve(obs["target"])
            if not source or not target:
                action = "inspect missing revision"
            elif git("merge-base", "--is-ancestor", source, target).returncode == 0:
                action = "verify existing merge and CI; do not remerge"
        if obs.get("ci") in ("failed", "pending"):
            action += " / hold integration for CI"
        results[key] = dict(**job, action=action, observation=obs)
    known = {v["token"] for v in results.values()}
    return dict(active=results, untracked=sorted(set(observations) - known),
                registered=[n for n, a in data["agents"].items() if not a.get("stopped_at")])


def export(root, data, skills):
    ctl = data["control"]
    def write(name, obj):
        board.replace(root / name, json.dumps(obj, indent=2) + "\n")
    write("orders.json", [r["active"] for r in ctl["runs"].values() if r.get("active")])
    write("snapshot.json", snapshot(data, skills))
    write("lessons.json", ctl["lessons"])
    # The board is authoritative. Repair a partial last append on the next pass.
    path = root / "events.ndjson"
    old = path.read_bytes() if path.exists() else b""
    log = b"".join((json.dumps(e) + "\n").encode() for e in ctl["events"])
    require(log.startswith(old), "event log differs from board; inspect backups")
    with path.open("ab") as stream:
        stream.write(log[len(old):])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("data.json"))
    p.add_argument("--skills", type=Path, help="trusted directory of skill folders")
    p.add_argument("command", choices="snapshot propose schedule apply pass fail resume reconcile signal learn validate transfer".split())
    p.add_argument("args", nargs="*")
    args = p.parse_args()
    cmd, fields = args.command, args.args
    root = args.data.parent
    skills = workflows.discover(args.skills)
    with board.lock(args.data):
        data = json.loads(args.data.read_text(encoding="utf-8"))
        ctl = data.setdefault("control", dict(events=[], runs={}, lessons={}))
        existing = root / "events.ndjson"
        if existing.exists():
            expected = "".join(json.dumps(e) + "\n" for e in ctl["events"]).encode()
            require(expected.startswith(existing.read_bytes()), "event log differs from board")
        proposal = root / "orders-next.json"
        result = None
        if cmd == "schedule":
            board.replace(proposal, json.dumps(schedule(data, skills, fields)))
        elif cmd == "propose":
            view = snapshot(data, skills)
            orders = [dict(item=k, stage=view["eligible"][k]["stage"], worker=w)
                      for k, w in (f.split("=", 1) for f in fields)]
            board.replace(proposal, json.dumps(dict(revision=view["revision"], orders=orders)))
        elif cmd == "apply":
            batch = json.loads(proposal.read_text())
            require("profile" not in batch, "apply this proposal with runtime.py")
            dispatch(data, batch, skills)
        elif cmd in ("pass", "fail"):
            finish(data, *fields, fail=cmd == "fail")
        elif cmd == "resume":
            key, stage, reason = fields
            run = ctl["runs"][key]
            require(run.get("paused") and reason.strip(), "pause and diagnose first")
            idx = run["pipeline"].index(stage)
            require(idx <= len(run["passed"]), "cannot skip stages")
            run.update(paused=False, passed=run["passed"][:idx])
            emit(data, "stage.reset", key, stage=stage, reason=reason)
        elif cmd == "signal":
            kind, key = fields
            require(key in data["items"] or key == "*", "unknown item")
            if kind.startswith("resource."):
                ctl["pressure"] = kind == "resource.pressure"
            emit(data, kind, key, action=ACTIONS[kind])
        elif cmd == "reconcile":
            result = reconcile(data, json.loads(Path(fields[0]).read_text()) if fields else {})
        elif cmd in ("learn", "validate", "transfer"):
            workflows.record(data, emit, cmd, *fields)
        view = snapshot(data, skills)
        errors = list(board.problems(data))
        require(not errors, "\n".join(errors))
        if cmd not in ("snapshot", "reconcile", "propose", "schedule"):
            board.save(args.data, data)
        export(root, data, skills)
        print(json.dumps(result if result is not None else view["eligible"], indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Campaign error: {exc}")
