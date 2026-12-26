#!/usr/bin/env python3
"""Update a campaign board that lives in a plain folder. Needs Python 3.9+ and nothing else.

data.json is the record. Every command changes it under a lock and rewrites data.js, which the page reads.

  board.py init "Spring clean-up"                    start an empty board (keeps an existing one)
  board.py now REPO "One line on the current work"   say what a repo is on ("" when idle)
  board.py set ITEM --status in_progress --agent builder --effort medium
  board.py step ITEM CHECK 0.25|0.5|0.75             started | built | tested and waiting
  board.py pass ITEM CHECK --evidence https://...    tick an acceptance check
  board.py log REPO "What happened" --link https://...
  board.py agent NAME --repo REPO --role builder --item ITEM --doing "..." --model M --effort E
  board.py agent NAME --stop                         report every start, change of work and stop
  board.py usage METER 42 --label "5-hour limit" --unit % --resets-at TIME   only real readings
  board.py verify ITEM                               coordinator only: second check done, item finished
  board.py summary                                   percent done and what needs the user, as text
  board.py validate                                  find mistakes in the data
  board.py build                                     rewrite data.js after editing data.json by hand
  board.py finish                                    freeze the clock when the campaign ends

Use --data PATH before the command to point at another data.json, and --at TIME on step, pass, log,
usage and verify when it happened earlier than now (UTC, like 2030-01-31T18:05:00Z).
"""
import argparse, contextlib, json, os, sys, time
from datetime import datetime, timezone
from pathlib import Path

STATUS = ["todo", "in_progress", "in_review", "merged_shared", "needs_user", "blocked", "done"]
WEIGHT = {"S": 1, "M": 3, "L": 8}


def utc(text=None):
    if text is None:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError(f"{text}: add Z for UTC")
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@contextlib.contextmanager
def lock(path):
    name, deadline = str(path) + ".lock", time.time() + 20
    while True:
        try:
            os.close(os.open(name, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            if time.time() > deadline:
                sys.exit(f"{name} has been there for 20 seconds. If no other agent is writing, delete it.")
            time.sleep(0.1)
    try:
        yield
    finally:
        os.unlink(name)


def replace(path, text):
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, path)


def save(path, data):
    text = json.dumps(data, indent=1, ensure_ascii=False)
    replace(path, text + "\n")
    replace(path.with_name("data.js"), "window.CAMPAIGN_DATA = " + text + ";\n")


def progress(item, partial=False):
    """The same arithmetic as the page: share of checks passed, at most 90% until verified."""
    if item.get("status") == "done":
        return 1.0
    checks = list(item.get("checks", {}).values())
    if not checks:
        return 0.0
    part = lambda c: 1 if c.get("done") else max([min(0.75, s["to"]) for s in c.get("steps", [])] or [0]) if partial else 0
    return min(0.9, sum(map(part, checks)) / len(checks))


def percent(items, partial=False):
    total = sum(i.get("weight", 0) for i in items)
    return 100 * sum(i.get("weight", 0) * progress(i, partial) for i in items) / total if total else 0.0


def problems(data):
    items, repos = data.get("items", {}), data.get("repos", {})
    start = data.get("campaign", {}).get("started_at", "")
    if not start:
        yield "campaign.started_at is missing, so the chart has no start"
    for key, i in items.items():
        if i.get("repo") not in repos:
            yield f"{key}: repo {i.get('repo')!r} is not in repos"
        if i.get("status") not in STATUS:
            yield f"{key}: unknown status {i.get('status')!r}"
        if not i.get("weight"):
            yield f"{key}: no weight, so it doesn't count"
        if not i.get("checks"):
            yield f"{key}: no acceptance checks"
        if i.get("status") in ("needs_user", "blocked") and not i.get("ask"):
            yield f"{key}: {i['status']} without an ask"
        if i.get("status") == "done" and not i.get("verified_at") and not i.get("baseline"):
            yield f"{key}: done without verified_at (set baseline: true if it was finished before the start)"
        for other in i.get("depends_on", []):
            if other not in items:
                yield f"{key}: depends on {other}, which doesn't exist"
        for n, c in i.get("checks", {}).items():
            if c.get("done") and not (c.get("at") or c.get("baseline") or i.get("baseline")):
                yield f"{key}.{n}: passed without a time (set baseline: true if it passed before the start)"
            if c.get("done") and not c.get("evidence"):
                yield f"{key}.{n}: passed without evidence"
            for s in c.get("steps", []):
                if not 0 < s.get("to", 0) <= 0.75:
                    yield f"{key}.{n}: a step must be above 0 and at most 0.75"


def summary(data):
    items, repos = data["items"], data["repos"]
    every = list(items.values())
    done = sum(i["status"] == "done" for i in every)
    print(f"{percent(every):.1f}% done, {percent(every, True):.1f}% counting work in progress. {done} of {len(every)} items finished.")
    for key, r in sorted(repos.items(), key=lambda kv: kv[1].get("order", 99)):
        mine = [i for i in every if i["repo"] == key]
        print(f"- {r.get('label', key)}: {percent(mine):.0f}%. {r.get('now') or 'Idle'} (updated {r.get('updated_at', 'never')})")
    for key, i in items.items():
        if i["status"] in ("needs_user", "blocked"):
            print(f"! {key} {i['status'].replace('_', ' ')}: {i.get('ask') or i['title']}")
        if i["status"] == "in_review":
            print(f"? {key} in review, reviewer: {i.get('reviewer') or 'NOBODY'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=Path, default=Path(__file__).with_name("data.json"))
    sub = p.add_subparsers(dest="do", required=True)

    def add(name, *args):
        command = sub.add_parser(name)
        for each in args:
            command.add_argument(each)
        return command

    add("init", "title")
    add("now", "repo", "text")
    s = add("set", "item")
    s.add_argument("--status", choices=[x for x in STATUS if x != "done"])
    for flag in ("agent", "effort", "reviewer", "ask", "note"):
        s.add_argument("--" + flag)
    s.add_argument("--pr", action="append", default=[], help="add a pull request link")
    s = add("step", "item", "check")
    s.add_argument("to", type=float, choices=[0.25, 0.5, 0.75])
    s.add_argument("--at")
    s = add("pass", "item", "check")
    s.add_argument("--evidence", required=True)
    s.add_argument("--at")
    s = add("log", "repo", "text")
    s.add_argument("--link", default="")
    s.add_argument("--at")
    s = add("agent", "name")
    s.add_argument("--role", choices=["coordinator", "lead", "builder", "reviewer"])
    for flag in ("repo", "item", "doing", "model", "effort"):
        s.add_argument("--" + flag)
    s.add_argument("--stop", action="store_true")
    s = add("usage", "meter")
    s.add_argument("value", type=float)
    for flag in ("label", "unit", "resets-at", "at"):
        s.add_argument("--" + flag)
    add("verify", "item").add_argument("--at")
    for name in ("summary", "validate", "build", "finish"):
        add(name)
    a = p.parse_args()
    if a.do == "init" and not a.data.exists():
        save(a.data, {"campaign": {"title": a.title, "started_at": utc()}, "repos": {}, "items": {}, "agents": {}, "usage": {}, "log": []})
        return print(f"Started {a.data}. Add repos and items to it, then run: board.py validate")
    with lock(a.data):
        data = json.loads(a.data.read_text(encoding="utf-8"))
        if a.do == "init":
            sys.exit(f"{a.data} exists already. Nothing changed.")
        if a.do == "summary":
            return summary(data)
        if a.do == "validate":
            found = list(problems(data))
            print("\n".join(found) or "No problems found.")
            sys.exit(bool(found))
        pick = lambda kind, key: data[kind].get(key) or sys.exit(f"No {kind[:-1]} called {key}. Nothing changed.")
        stamp = utc(getattr(a, "at", None))
        if a.do == "now":
            pick("repos", a.repo).update(now=a.text, updated_at=stamp)
        elif a.do == "log":
            if a.repo:
                pick("repos", a.repo)
            data["log"].append({"at": stamp, "repo": a.repo, "text": a.text, "link": a.link})
        elif a.do == "agent":
            who = data.setdefault("agents", {}).setdefault(a.name, {"started_at": stamp})
            who.update({k: v for k in ("repo", "role", "item", "doing", "model", "effort") if (v := getattr(a, k)) is not None})
            who["updated_at"] = stamp
            if who.get("repo"):
                pick("repos", who["repo"])["updated_at"] = stamp
            who.pop("stopped_at", None)
            if a.stop:
                who["stopped_at"] = stamp
        elif a.do == "usage":
            meter = data.setdefault("usage", {}).setdefault(a.meter, {"label": a.meter, "unit": "%", "readings": []})
            meter.update({k: v for k in ("label", "unit") if (v := getattr(a, k)) is not None})
            if a.resets_at:
                meter["resets_at"] = utc(a.resets_at)
            meter["readings"].append({"at": stamp, "value": a.value})
        elif a.do == "finish":
            data["campaign"]["as_of"] = stamp
        elif a.do != "build":
            item = pick("items", a.item)
            if a.do == "set":
                item.update({k: v for k in ("status", "agent", "effort", "reviewer", "ask", "note") if (v := getattr(a, k)) is not None})
                item["prs"] = list(dict.fromkeys(item.get("prs", []) + a.pr))
            elif a.do == "verify":
                left = [n for n, c in item["checks"].items() if not c.get("done")]
                if left:
                    sys.exit(f"{a.item} still has open checks: {', '.join(left)}. Nothing changed.")
                item.update(status="done", verified_at=stamp, ask="")
            else:
                check = item["checks"].get(a.check) or sys.exit(f"{a.item} has no check {a.check}. Nothing changed.")
                if a.do == "step":
                    check.setdefault("steps", []).append({"at": stamp, "to": a.to})
                    if item["status"] == "todo":
                        item["status"] = "in_progress"
                else:
                    if not a.evidence.startswith("https://"):
                        sys.exit("Evidence must be a full https link. Nothing changed.")
                    check.update(done=True, at=stamp, evidence=a.evidence)
            item["updated_at"] = pick("repos", item["repo"])["updated_at"] = utc()
        save(a.data, data)


if __name__ == "__main__":
    main()
