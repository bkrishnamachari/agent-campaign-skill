"""Campaign rules shared by validation, the CLI and the external watchdog."""
from collections import Counter
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

ACTIVE = ("in_progress", "in_review", "merged_shared")
DEFAULTS = {"heartbeat": 15, "replace": 30, "diagnose": 45, "escalate": 60}


def link(value):
    url = urlsplit(value or "")
    return url.scheme == "https" and url.hostname and not any(c.isspace() for c in value)


def identity(value):
    return (value or "").strip().casefold()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def builders(item):
    """Keep builder exclusions across reopenings, even without a new search."""
    names = set()
    for generation in [item, *item.get("history", [])]:
        names.add(identity(generation.get("agent")))
        for trial in generation.get("search", {}).get("attempts", {}).values():
            names.add(identity(trial["worker"]))
    return names - {""}


def prior_participants(item):
    names = builders(item)
    for generation in [item, *item.get("history", [])]:
        names.add(identity(generation.get("reviewer")))
        names.update(map(identity, generation.get("participants", [])))
        search = generation.get("search", {})
        for record in search.get("results", []) + search.get("reviews", []):
            names.add(identity(record["judge"]))
    return names


def verification_errors(data, key):
    i = data["items"][key]
    if not i.get("checks") or any(not c.get("done") or not link(c.get("evidence"))
                                  for c in i["checks"].values()):
        yield f"{key}: all checks need passing evidence"
    for dep in i.get("depends_on", []):
        if data["items"].get(dep, {}).get("status") != "done":
            yield f"{key}: unfinished dependency {dep}"
    if i.get("baseline"):
        return
    v = i.get("verification", {})
    if not i.get("prs") or not all(link(p) for p in i["prs"]):
        yield f"{key}: missing PR link"
    if not re.fullmatch(r"[a-fA-F0-9]{40}([a-fA-F0-9]{24})?", v.get("commit", "")):
        yield f"{key}: need full integrated commit SHA"
    if not all(link(v.get(k)) for k in ("merge", "tests", "review")):
        yield f"{key}: missing merge, test or approval evidence"
    people = [i.get("agent"), i.get("reviewer")]
    if i.get("risk") == "high":
        people.append(v.get("second_reviewer"))
        if not link(v.get("second_review")) or v.get("second_review") == v.get("review"):
            yield f"{key}: high risk requires a second review link"
    if builders(i).intersection(map(identity, people[1:])):
        yield f"{key}: competing builders cannot approve the item"
    ids = set(map(identity, people))
    if "" in ids or len(ids) != len(people):
        yield f"{key}: need distinct builder and independent reviewer(s)"


def audit_errors(data):
    audit = data["campaign"].get("audit", {})
    if not data["items"] or any(i["status"] != "done" for i in data["items"].values()):
        yield "Finish every item before the final audit"
    participants = {k for k, a in data.get("agents", {}).items() if a.get("role") != "auditor"}
    participants.update(a.get("auditor") for a in data["campaign"].get("past_audits", []))
    for i in data["items"].values():
        participants.update(prior_participants(i))
        participants.update([i.get("agent"), i.get("reviewer"),
                             i.get("verification", {}).get("second_reviewer")])
        for old in i.get("history", []):
            participants.update(old.get("participants", []))
    auditor = identity(audit.get("auditor"))
    if not auditor or auditor in map(identity, participants):
        yield "Final audit requires a fresh auditor"
    if not link(audit.get("report")):
        yield "Missing final audit report"
    runs = audit.get("runs", {})
    if set(runs) != set(data["repos"]) or not all(link(url) for url in runs.values()):
        yield "Supply green hosted CI evidence for every repo"
    if audit.get("inventory") != digest(data["items"]):
        yield "Inventory changed since final audit"


def limits(campaign):
    return 2 if campaign.get("mode") == "light" else 6


def overlaps(paths, reserved):
    """Paths are literal Git paths. A parent directory reserves every child."""
    return any(a == b or a.startswith(b + "/") or b.startswith(a + "/")
               for a in paths for b in reserved)


def monorepo_errors(data):
    if len(data["repos"]) != 1:
        yield "Monorepo mode needs exactly one physical repository"
    items = data["items"]
    try:
        TopologicalSorter({k: i.get("depends_on", []) for k, i in items.items()}).prepare()
    except CycleError as exc:
        yield "Dependency cycle: " + " -> ".join(exc.args[1])
    held = {}
    for key, item in items.items():
        stream = item.get("workstream")
        if not isinstance(stream, str) or not stream.strip() or stream != stream.strip():
            yield f"{key}: supply a workstream name"
        paths = item.get("paths")
        if not isinstance(paths, list) or not paths or any(
            not isinstance(p, str) or not p.strip() or p != p.strip() or
            any(c in p for c in "\\*?[]") or any(x in ("", ".", "..") for x in p.split("/"))
            for p in paths
        ):
            yield f"{key}: supply literal repo-relative paths"
            continue
        if item["status"] in ACTIVE:
            for dep in item.get("depends_on", []):
                if items.get(dep, {}).get("status") != "done":
                    yield f"{key}: waiting for {dep}"
            for other, reserved in held.items():
                if overlaps(paths, reserved):
                    yield f"{key}: write paths overlap active item {other}"
            held[key] = paths


def issues(data):
    for key, item in data.get("items", {}).items():
        yield from assurance_errors(key, item)
    camp = data["campaign"]
    if camp.get("mode", "full") not in ("full", "light", "monorepo"):
        yield "Unknown mode"
    if camp.get("mode") == "monorepo":
        yield from monorepo_errors(data)
    if camp.get("mode") == "light" and len(data["repos"]) > 1:
        yield "Light mode supports one repo"
    cap = camp.get("cap", limits(camp))
    if type(cap) is not int or cap < 1:
        yield "Cap must be a positive integer"
    elif sum(not a.get("stopped_at") for a in data.get("agents", {}).values()) > cap:
        yield "Global agent cap exceeded"
    knobs = {**DEFAULTS, **camp.get("thresholds", {})}
    if (not all(type(v) is int and v > 0 for v in knobs.values())
            or knobs["heartbeat"] >= knobs["replace"] or knobs["diagnose"] >= knobs["escalate"]):
        yield "Invalid watchdog thresholds"
    for key, i in data["items"].items():
        if i.get("risk", "standard") not in ("standard", "high"):
            yield f"{key}: unknown risk"
        if i["status"] == "done":
            yield from verification_errors(data, key)
        elif i.get("verified_at") or i.get("verification") or i.get("baseline"):
            yield f"{key}: stale verification or unfinished baseline"
    for key, run in data.get("control", {}).get("runs", {}).items():
        i = data["items"][key]
        job = run.get("active")
        if job:
            a = data["agents"].get(job["worker"], {})
            if (a.get("stopped_at") or a.get("item") != key or a.get("role") != job["stage"]
                    or i["status"] not in ACTIVE[:2]):
                yield f"{key}: release the active stage through campaign.py first"
        passed = {p["stage"]: p for p in run["passed"]}
        if i["status"] in ("merged_shared", "done"):
            if list(passed) != run["pipeline"]:
                yield f"{key}: incomplete workflow"
            elif (i.get("agent") != passed["implement"]["worker"]
                  or i.get("reviewer") != passed["review"]["worker"]):
                yield f"{key}: wrong workflow identities"
            elif i["status"] == "done":
                v = i.get("verification", {})
                if (v.get("review") != passed["review"]["evidence"] or
                        (i.get("risk") == "high" and
                         ("second-review" not in passed or
                          v.get("second_reviewer") != passed["second-review"]["worker"] or
                          v.get("second_review") != passed["second-review"]["evidence"]))):
                    yield f"{key}: verification differs from approved stages"
    if "audit" in camp:
        yield from audit_errors(data)


def reopen(data, key, reason, stamp):
    """Invalidate the affected dependency closure, retaining each prior generation."""
    affected = {key}
    while True:
        more = {k for k, i in data["items"].items() if affected.intersection(i.get("depends_on", []))}
        if more <= affected:
            break
        affected.update(more)
    camp = data["campaign"]
    camp.pop("as_of", None)
    if "audit" in camp:
        camp.setdefault("past_audits", []).append({**camp.pop("audit"), "until": stamp})
    for k in sorted(affected):
        i = data["items"][k]
        if k != key and i["status"] == "todo" and "assurance" not in i and not any(
                c.get("done") or c.get("steps") for c in i["checks"].values()):
            continue
        run = data.get("control", {}).get("runs", {}).pop(k, None)
        if run and run.get("active"):
            raise SystemExit(f"{k}: release active stage before reopening")
        if run:
            data["control"].setdefault("archive", []).append(dict(item=k, run=run))
        history = i.setdefault("history", [])
        participants = [i.get("agent"), i.get("reviewer"), i.get("verification", {}).get("second_reviewer")]
        if "search" in i:
            for trial in i["search"]["attempts"].values():
                trial.setdefault("ended", stamp)
        history.append({**{a: b for a, b in i.items() if a != "history"},
                        "until": stamp, "reason": reason, "participants": participants})
        for row in i.get("assurance", {}).values():
            row["mutants"] = dict.fromkeys(row.get("mutants", {}))
            for metric in (*ASSURANCE, "samples"):
                row.pop(metric, None)
        for field in ("search", "verification", "verified_at", "baseline", "reviewer", "agent", "note", "started_at"):
            i.pop(field, None)
        i.update(status="blocked", ask=reason if k == key else f"Recheck after {key}: {reason}",
                 updated_at=stamp, prs=[], checks={n: {"text": c["text"], "done": False}
                                                  for n, c in i["checks"].items()})
        data["log"].append({"at": stamp, "repo": i["repo"], "text": f"Reopened {k}: {reason}"})


def minutes(end, start):
    return (datetime.fromisoformat(end.replace("Z", "+00:00")) -
            datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds() / 60


def watch(data, now):
    camp = data["campaign"]
    if camp.get("as_of"):
        return
    t = {**DEFAULTS, **camp.get("thresholds", {})}
    live = {k: a for k, a in data.get("agents", {}).items() if not a.get("stopped_at")}
    if not any(a.get("role") == "coordinator" for a in live.values()):
        yield "Missing coordinator: alert owner and recover from notes"
    for name, a in live.items():
        age = minutes(now, a["updated_at"])
        if age >= t["heartbeat"]:
            action = "investigate or replace" if age >= t["replace"] else "check job"
            yield f"{a.get('role', 'agent')} {name}: silent {int(age)} min, {action}"
    for k, i in data["items"].items():
        if i["status"] not in ACTIVE:
            continue
        for name, trial in i.get("search", {}).get("attempts", {}).items():
            if not trial.get("ended") and trial.get("decision") == "reset":
                yield f"{k}/{name}: plateau, checkpoint and consider fresh start"
        times = [i.get("started_at", camp["started_at"])]
        for c in i["checks"].values():
            if c.get("at"):
                times.append(c["at"])
            times.extend(s["at"] for s in c.get("steps", []))
        age = min(minutes(now, at) for at in times)
        if age >= t["diagnose"]:
            action = "escalate or split" if age >= t["escalate"] else "diagnose"
            yield f"{k}: no progress for {int(age)} min, {action}"


def allocation(data):
    """Recommend work, leaving scheduling and budget decisions to the coordinator."""
    items = data["items"]
    live = sum(not a.get("stopped_at") for a in data["agents"].values())
    free = data["campaign"].get("cap", limits(data["campaign"])) - live
    review = [k for k, i in items.items() if i["status"] == "in_review" and not i.get("reviewer")]
    ready = [k for k, i in items.items() if i["status"] == "todo" and
             all(items[d]["status"] == "done" for d in i.get("depends_on", []))]
    consumers = Counter(d for i in items.values() for d in i.get("depends_on", []))
    ready.sort(key=lambda k: (consumers[k], items[k]["weight"]), reverse=True)
    queue = [f"review {k}" for k in review]
    mono = data["campaign"].get("mode") == "monorepo"
    reserved = [p for i in items.values() if i["status"] in ACTIVE for p in i.get("paths", [])] if mono else []
    for k in ready:
        if len(queue) >= free:
            break
        if mono:
            paths = items[k]["paths"]
            if overlaps(paths, reserved):
                continue
            reserved.extend(paths)
        queue.append(f"build {k}")
    return f"{free} free slots. Suggested next work: " + (", ".join(queue[:free]) or "none")


ASSURANCE = ("proof", "witness", "coverage", "semantics", "human_review")


def assurance_errors(key, item):
    """Validate the evidence ledger. Proof checking happens in the linked build."""
    if "assurance" not in item:
        return
    ledger = item["assurance"]
    if not isinstance(ledger, dict) or not ledger:
        yield f"{key}: expected one or more named claims"
        return
    for name, row in ledger.items():
        label = f"{key}/{name}"
        fields = {"domain", "spec_sha256", "commit", "mutants", "samples", *ASSURANCE}
        if (not isinstance(name, str) or not name.strip() or not isinstance(row, dict)
                or set(row) - fields or not isinstance(row.get("domain"), str)
                or not row["domain"].strip() or not isinstance(row.get("spec_sha256"), str)
                or not re.fullmatch("[a-f0-9]{64}", row["spec_sha256"])):
            yield f"{label}: invalid claim, domain or frozen specification digest"
            continue
        commit = row.get("commit", "")
        if not isinstance(commit, str) or not re.fullmatch("[a-f0-9]{40}([a-f0-9]{24})?", commit):
            yield f"{label}: supply full evidence commit"
        mutants = row.get("mutants", {})
        if not isinstance(mutants, dict):
            yield f"{label}: expected named mutants"
            continue
        for field in (*ASSURANCE, "samples"):
            if field in row and not evidence_url(row[field]):
                yield f"{label}: invalid {field} evidence"
        for mutation, result in mutants.items():
            if mutation.strip() and result is None:
                continue
            if (not mutation.strip() or not isinstance(result, dict)
                    or set(result) != {"outcome", "evidence"}
                    or result["outcome"] not in ("killed", "survived", "inconclusive")
                    or not evidence_url(result["evidence"])):
                yield f"{label}: invalid mutant {mutation}"
        if item.get("status") == "done":
            if commit != item.get("verification", {}).get("commit"):
                yield f"{label}: assurance revision differs from integrated commit"
            missing = set(ASSURANCE) - row.keys()
            if missing:
                yield f"{label}: missing {', '.join(sorted(missing))}"
            if not mutants or any(not isinstance(m, dict) or m.get("outcome") != "killed"
                                  for m in mutants.values()):
                yield f"{label}: require a nonempty suite with all mutants detected"


def evidence_url(value):
    try:
        return isinstance(value, str) and bool(link(value))
    except ValueError:
        return False
