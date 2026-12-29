"""Offline comparison of completed CI runs exported in gh run view JSON format."""
import json
import re
from datetime import datetime
from pathlib import Path


def instant(value):
    if isinstance(value, str):
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo and dt.year > 1970:
            return dt
    raise ValueError("missing or unzoned job timestamp")


def measure(paths, seen):
    jobs, runs, revisions, skipped = [], [], set(), 0
    for path in paths:
        run = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(run, dict) or not isinstance(run.get("jobs"), list) or not run["jobs"]:
            raise ValueError(f"{path}: no job list")
        url, sha = run.get("url"), run.get("headSha")
        if not isinstance(url, str) or not re.fullmatch(r"https://[^/\s]+/[^\s]+", url):
            raise ValueError(f"{path}: expected an HTTPS run URL")
        if url in seen:
            raise ValueError(f"duplicate run {url}")
        seen.add(url)
        if not isinstance(sha, str) or not re.fullmatch("(?:[0-9a-f]{40}|[0-9a-f]{64})", sha):
            raise ValueError(f"{path}: missing full head SHA")
        revisions.add(sha)
        if run.get("status") != "completed" or not run.get("conclusion"):
            raise ValueError(f"{path}: incomplete run")
        runs.append(dict(url=url, conclusion=run["conclusion"]))
        ids = set()
        for job in run["jobs"]:
            if not isinstance(job, dict) or job.get("status") != "completed" or not job.get("conclusion"):
                raise ValueError(f"{path}: incomplete job")
            ident = job.get("databaseId")
            if not isinstance(ident, int) or ident in ids:
                raise ValueError(f"{path}: missing or duplicate job ID")
            ids.add(ident)
            if job["conclusion"] == "skipped":
                skipped += 1
                continue
            start, end = instant(job.get("startedAt")), instant(job.get("completedAt"))
            if end < start or not isinstance(job.get("name"), str):
                raise ValueError(f"{path}: invalid job duration or name")
            jobs.append((start, end, job["name"]))
    if len(revisions) != 1 or not jobs:
        raise ValueError("each sample needs one revision and at least one timed job")
    end, last = max((b, name) for _, b, name in jobs)
    return dict(sha=revisions.pop(), runs=runs, timed=len(jobs), skipped=skipped, last=last,
                elapsed=(end - min(a for a, _, _ in jobs)).total_seconds(),
                machine=sum((b - a).total_seconds() for a, b, _ in jobs))


def compare(before, after, head):
    seen = set()
    old, new = measure(before, seen), measure(after, seen)
    if new["sha"] != head:
        raise ValueError("after sample does not match --head")
    def metric(key):
        a, b = old[key], new[key]
        return f"{a:g}s → {b:g}s ({b-a:+g}s)"
    text = f"CI elapsed {metric('elapsed')} · machine {metric('machine')}"
    return dict(text=text, samples=[old, new])
