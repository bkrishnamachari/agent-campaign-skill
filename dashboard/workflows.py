"""Trusted scheduling metadata and independently validated transfer records."""
import json
from pathlib import Path

import policy

BASE = {"plan", "challenge", "implement", "test", "review", "second-review", "reflect"}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def discover(root):
    """Parse only one-line JSON schedule fields. Never execute skill content."""
    if root is None:
        return {}
    check(root.is_dir(), "missing skill directory")
    skills = {}
    for path in sorted(root.glob("*/SKILL.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0] != "---":
            continue
        for line in lines[1:lines.index("---", 1)]:
            if not line.startswith("schedule:"):
                continue
            name = path.parent.name
            rule = json.loads(line.split(":", 1)[1])
            check(name not in BASE and name not in skills and isinstance(rule, dict)
                  and set(rule) <= {"after", "kind", "tags"}
                  and rule["after"] in ("challenge", "implement", "test")
                  and isinstance(rule.get("kind", ""), str)
                  and isinstance(rule.get("tags", []), list)
                  and all(isinstance(t, str) and t for t in rule.get("tags", [])),
                  f"invalid schedule in {path}")
            skills[name] = dict(rule, digest=policy.digest(lines))
    return skills


def compose(item, skills):
    high = item.get("risk") == "high"
    stages = ["plan", "challenge"] if high or item.get("complex") else []
    stages += ["implement", "test", "review"]
    if high:
        stages.append("second-review")
    stages.append("reflect")
    result = []
    for stage in stages:
        result.append(stage)
        for name, rule in sorted(skills.items()):
            if (rule["after"] == stage and rule.get("kind", item.get("kind")) == item.get("kind")
                    and set(rule.get("tags", [])) <= set(item.get("tags", []))):
                result.append(name)
    return result


def matches(data):
    for_review = {}
    for name, lesson in data["control"]["lessons"].items():
        if not lesson.get("validator"):
            continue
        source = data["items"][lesson["source"]]
        if len(source.get("history", [])) != lesson["generation"]:
            continue
        for key, item in data["items"].items():
            if (key != lesson["source"] and item["status"] != "done"
                    and key not in lesson["results"]
                    and set(item.get("tags", [])) & set(lesson["tags"])):
                for_review.setdefault(key, []).append(dict(
                    lesson=name, action="avoid" if lesson["outcome"] == "negative" else "evaluate"))
    return for_review


def record(data, emit, cmd, name, *fields):
    lessons = data["control"]["lessons"]
    if cmd == "learn":
        path, = fields
        obj = json.loads(Path(path).read_text(encoding="utf-8"))
        source = data["items"][obj["source"]]
        check(name.strip() and name not in lessons and obj["outcome"] in ("positive", "negative")
              and set(obj) == {"source", "author", "outcome", "technique", "assumptions",
                               "tags", "commit", "evidence"}
              and all(isinstance(v, str) and v.strip() for k, v in obj.items() if k != "tags")
              and policy.link(obj["evidence"]) and isinstance(obj["tags"], list)
              and obj["tags"] and all(isinstance(t, str) and t.strip() for t in obj["tags"]),
              "invalid or duplicate lesson")
        lessons[name] = dict(obj, generation=len(source.get("history", [])), results={})
        emit(data, "lesson.proposed", obj["source"], lesson=name)
    elif cmd == "validate":
        judge, url = fields
        lesson = lessons[name]
        key = lesson["source"]
        run = data["control"]["runs"].get(key, {})
        excluded = policy.builders(data["items"][key]) | {policy.identity(lesson["author"])}
        excluded.update(policy.identity(a["worker"]) for a in run.get("attempts", []))
        check(not lesson.get("validator") and judge.strip() and policy.identity(judge) not in excluded
              and policy.link(url) and url != lesson["evidence"], "need independent validation")
        lesson.update(validator=judge, validation=url)
        emit(data, "lesson.validated", key, lesson=name, targets=[
            k for k, candidates in matches(data).items() if any(c["lesson"] == name for c in candidates)])
    else:
        target, outcome, url = fields
        check(outcome in ("success", "failed", "avoided", "inapplicable") and policy.link(url)
              and any(c["lesson"] == name for c in matches(data).get(target, [])), "invalid transfer")
        lessons[name]["results"][target] = dict(outcome=outcome, evidence=url)
        emit(data, "transfer." + outcome, target, lesson=name)
