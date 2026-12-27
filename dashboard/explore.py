"""Optional, coordinator-recorded searches. The board never runs candidate code."""
import json
import math
import re
import sys

import policy

COMMANDS = ("explore", "attempt", "checkpoint", "referee", "retire", "handoff")


def commands(add):
    for name in COMMANDS:
        p = add(name, "item")
        if name == "explore":
            p.add_argument("--metric", required=True)
            p.add_argument("--direction", choices=("min", "max"), required=True)
            p.add_argument("--harness", required=True, help="fixed evaluation specification URL")
            p.add_argument("--constraints", required=True)
        else:
            p.add_argument("attempt")
        if name in ("explore", "checkpoint"):
            for flag in ("commit", "evidence", "judge"):
                p.add_argument("--" + flag, required=True)
            p.add_argument("--score", type=float, required=True)
        if name == "checkpoint":
            p.add_argument("--tokens", type=int, help="incremental measured use")
        if name == "attempt":
            p.add_argument("--worker", required=True)
            p.add_argument("--branch", required=True)
            p.add_argument("--target", type=float)
            p.add_argument("--fresh-from", help="retired plateau attempt")
        if name == "referee":
            p.add_argument("--judge", required=True)
            for flag in ("calibrated", "repeating"):
                p.add_argument("--" + flag, choices=("yes", "no"), required=True)
            p.add_argument("--reason", required=True)


def best(search):
    choose = min if search["direction"] == "min" else max
    return choose(search["results"], key=lambda r: r["score"])


def workers(search):
    return {policy.identity(t["worker"]) for t in search["attempts"].values()}


def check(data, item, s):
    """Validate stored records too, including after an agent or owner changes."""
    trials = s["attempts"]
    if s["direction"] not in ("min", "max") or not policy.link(s["harness"]) or not s["results"]:
        raise ValueError("invalid evaluation plan")
    builders = workers(s) | {policy.identity(item.get("agent"))}
    if item.get("agent") != s["owner"]:
        raise ValueError("keep the integration owner until reopen")
    if "" in builders:
        raise ValueError("assign an owner and named workers")
    active = set()
    branches = set()
    for key, t in trials.items():
        if not key.strip() or not t["branch"].strip() or t["branch"] in branches:
            raise ValueError("use unique attempt IDs and isolated branches")
        branches.add(t["branch"])
        if "target" in t and not math.isfinite(t["target"]):
            raise ValueError("invalid target")
        if not t.get("ended"):
            agent = data["agents"].get(t["worker"], {})
            who = policy.identity(t["worker"])
            if (item["status"] != "in_progress" or who in active or agent.get("stopped_at")
                    or agent.get("role") != "builder" or agent.get("item") != t["item"]):
                raise ValueError("need a distinct active builder assigned to this item per open attempt")
            active.add(who)
    for r in s["results"] + s["reviews"]:
        if not policy.identity(r["judge"]) or policy.identity(r["judge"]) in builders:
            raise ValueError("judge must be independent of all builders")
        if r["attempt"] not in trials and r is not s["results"][0]:
            raise ValueError("unknown attempt")
    for r in s["results"]:
        if (not re.fullmatch(r"[a-fA-F0-9]{40}([a-fA-F0-9]{24})?", r["commit"])
                or not policy.link(r["evidence"]) or not math.isfinite(r["score"])
                or ("tokens" in r and (type(r["tokens"]) is not int or r["tokens"] <= 0))):
            raise ValueError("need full SHA, HTTPS evidence, finite score and positive token counts")


def issues(data):
    busy = set()
    branches = set()
    for key, item in data["items"].items():
        if "search" not in item:
            continue
        try:
            s = item["search"]
            check(data, item, s)
            for t in s["attempts"].values():
                if t["item"] != key:
                    raise ValueError("wrong item")
                if not t.get("ended"):
                    branch = (item["repo"], t["branch"])
                    if branch in branches:
                        raise ValueError("branch already in use")
                    branches.add(branch)
                    name = policy.identity(t["worker"])
                    if name in busy:
                        raise ValueError("worker already competing")
                    busy.add(name)
        except (ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError) as exc:
            yield f"{key}: invalid exploration ({exc})"


def apply(data, item, a, stamp):
    if item["status"] != "in_progress":
        sys.exit("Claim the item first")
    if hasattr(a, "judge"):
        judge = data.get("agents", {}).get(a.judge, {})
        if judge.get("role") not in ("coordinator", "lead", "reviewer") or judge.get("stopped_at"):
            sys.exit("Use a live independent coordinator, lead or reviewer")
    s = item.get("search")
    if a.do == "explore":
        if s or not a.constraints.strip() or not a.metric.strip():
            sys.exit("Need a new search with metric and constraints")
        s = item["search"] = dict(owner=item.get("agent"), metric=a.metric, direction=a.direction, harness=a.harness,
                                constraints=a.constraints, attempts={}, results=[], reviews=[])
    elif not s:
        sys.exit("Record a verified baseline with explore first")
    trials = s["attempts"]
    if a.do == "attempt":
        if a.attempt in trials:
            sys.exit("Use a new attempt ID")
        t = trials[a.attempt] = dict(worker=a.worker, branch=a.branch, at=stamp,
                                    item=a.item, seed=best(s)["commit"])
        if a.target is not None:
            t["target"] = a.target
        if a.fresh_from is not None:
            prev = trials.get(a.fresh_from, {})
            if (not prev.get("ended") or prev.get("decision") != "reset" or prev.get("replacement")
                    or policy.identity(a.worker) in {policy.identity(v["worker"]) for v in trials.values()
                                                   if v is not t}):
                sys.exit("Retire a plateaued attempt and use a fresh worker")
            prev["replacement"] = a.attempt
            t["fresh_from"] = a.fresh_from
        return
    if a.do != "explore":
        t = trials.get(a.attempt)
        if not t or t.get("ended"):
            sys.exit("Need an open attempt")
    if a.do == "handoff":
        # Explicit allowlist. Do not serialize item notes, history, verdicts or logs.
        print(json.dumps(dict(task=item["title"], repo=item["repo"], paths=item.get("paths", []),
                              checks=[c["text"] for c in item["checks"].values()],
                              constraints=s["constraints"], metric=s["metric"], direction=s["direction"],
                              seed=t["seed"], branch=t["branch"], target=t.get("target")), indent=2))
    elif a.do == "retire":
        t["ended"] = stamp
    elif a.do == "referee":
        if not a.reason.strip():
            sys.exit("Supply observations")
        decision = "reset" if a.calibrated == a.repeating == "yes" else "resume"
        t["decision"] = decision
        s["reviews"].append(dict(at=stamp, attempt=a.attempt, judge=a.judge, reason=a.reason,
                                 calibrated=a.calibrated, repeating=a.repeating, decision=decision))
    else:
        result = dict(at=stamp, attempt=getattr(a, "attempt", None), judge=a.judge,
                      commit=a.commit, evidence=a.evidence, score=a.score)
        if getattr(a, "tokens", None) is not None:
            result["tokens"] = a.tokens
        s["results"].append(result)
        if a.do == "checkpoint" and best(s) is result:
            t.pop("decision", None)  # New evidence supersedes a stale reset.
