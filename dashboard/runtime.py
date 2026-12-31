"""Provider-neutral host bridge for the Agent Campaign controller."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

import adapters
import board
import campaign
from campaign import require
import policy
import stores
import workflows


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(data):
    errors = list(board.problems(data))
    require(not errors, "\n".join(errors))


def active(data):
    return {r["active"]["token"]: r["active"] for r in data["control"]["runs"].values()
            if r.get("active")}


def task_digest(item):
    return policy.digest({k: item.get(k) for k in (
        "repo", "title", "risk", "requires", "paths", "depends_on", "kind", "tags", "complex")})


def available(data, order, routes):
    route = routes.get(order["worker"])
    item = data["items"][order["item"]]
    if not route or not adapters.supports(route, order["stage"], item):
        return False
    if route["adapter"] == "command":
        for job in active(data).values():
            other = routes.get(job["worker"], {})
            if (other.get("adapter") == "command" and
                    Path(other["cwd"]).resolve() == Path(route["cwd"]).resolve()):
                return False
    return True


class Host:
    def __init__(self, root, profile, skills):
        self.root = root
        self.path = root / "data.json"
        self.cursor = root / ".checkpoint"
        self.profile = profile
        self.skills = skills
        self.name = profile["host"]
        require(isinstance(self.name, str) and self.name.strip(), "missing host identity")
        require("store" in profile or not self.cursor.exists(), "checkpoint store required")
        self.store = stores.open_store(profile["store"]) if "store" in profile else None

    def load(self):
        data = read(self.path)
        validate(data)
        ctl = data.setdefault("control", dict(runs={}, events=[], lessons={}))
        log = self.root / "events.ndjson"
        if log.exists():
            expected = "".join(json.dumps(e) + "\n" for e in ctl["events"]).encode()
            require(expected.startswith(log.read_bytes()), "journal mismatch")
        return data

    def position(self, version):
        board.replace(self.cursor, json.dumps(dict(store=policy.digest(self.profile["store"]),
                                                   version=version)))

    def save(self, data):
        validate(data)
        view = campaign.snapshot(data, self.skills)
        require(self.store or not self.cursor.exists(), "checkpoint store required")
        if self.store:
            expected = None
            if self.cursor.exists():
                cursor = read(self.cursor)
                require(cursor["store"] == policy.digest(self.profile["store"]), "store changed")
                expected = cursor["version"]
            # Commit the intent remotely before permitting any external side effect.
            rev = self.store.write(data, expected)
        board.save(self.path, data)
        if self.store:
            self.position(rev)
        campaign.export(self.root, data, self.skills)
        return view["revision"]

    def restore(self):
        require(self.store, "configure a checkpoint store first")
        for name in ("data.json", "data.js", ".checkpoint", "events.ndjson", "orders-next.json",
                     "orders.json", "snapshot.json", "lessons.json"):
            require(not (self.root / name).exists(), "restore into a fresh private board directory")
        data, version = self.store.read()
        require(version and data, "no checkpoint")
        validate(data)
        campaign.snapshot(data, self.skills)
        board.save(self.path, data)
        self.position(version)
        campaign.export(self.root, data, self.skills)
        return self.recover(data)

    def plan(self, data, apply):
        report = adapters.discover(self.profile)
        routes = {w: adapters.expand(r) for w, r in self.profile.get("workers", {}).items()
                  if report["workers"][w]["available"]}
        path = self.root / "orders-next.json"
        if not apply:
            proposal = campaign.schedule(data, self.skills, routes,
                                         lambda trial, order: available(trial, order, routes))
            proposal["profile"] = policy.digest(self.profile)
            board.replace(path, json.dumps(proposal))
            return dict(proposal=proposal, capabilities=report,
                        fallback=None if proposal["orders"] else
                        "Check eligible stages, worker capabilities and capacity. Use manual review if needed.")
        proposal = read(path)
        require(proposal["profile"] == policy.digest(self.profile), "host profile changed")
        require(proposal["revision"] == policy.digest([data, self.skills]), "stale proposal")
        # Recheck availability for the whole batch before committing anything.
        require(isinstance(proposal["orders"], list), "invalid orders")
        for order in proposal["orders"]:
            require(available(data, order, routes), "worker unavailable or incompatible")
            campaign.dispatch(data, dict(orders=[order], revision=policy.digest([data, self.skills])),
                              self.skills)
            route = routes[order["worker"]]
            job = data["control"]["runs"][order["item"]]["active"]
            assignment = dict(host=self.name, route=policy.digest(route),
                              task=task_digest(data["items"][job["item"]]), **adapters.public(route))
            data["control"].setdefault("bindings", {})[job["token"]] = assignment
            data["agents"][order["worker"]].update(host=self.name, **adapters.public(route))
            campaign.emit(data, "worker.bound", **job, **assignment)
        if proposal["orders"]:
            self.save(data)
        return list(active(data).values())

    def recover(self, data):
        ctl = data["control"]
        observations = {t: {"session": r["state"]} for t, r in ctl.get("receipts", {}).items()
                        if t in active(data)}
        report = campaign.reconcile(data, observations)
        for job in report["active"].values():
            token = job["token"]
            job["binding"] = ctl.get("bindings", {}).get(token)
            job["receipt"] = ctl.get("receipts", {}).get(token)
            if job["receipt"] and job["receipt"].get("pending"):
                job["action"] = "inspect interrupted request before any new action"
            elif job["binding"] and not job["receipt"]:
                job["action"] = "reserved without launch receipt; confirm owner"
        report["eligible"] = campaign.snapshot(data, self.skills)["eligible"]
        return report

    def update(self, data, token, reply, action):
        job = active(data)[token]
        receipts = data["control"]["receipts"]
        rec = receipts[token]
        adapters.validate(reply)
        require(not rec.get("session") or reply.get("session", rec["session"]) == rec["session"],
                "session mismatch")
        if rec["state"] in ("completed", "failed", "stopped"):
            require(rec["state"] == reply["state"], "terminal session")
        rec.pop("pending", None)
        rec.update({k: v for k, v in reply.items() if k != "output"})
        rec.update(at=board.utc(), action=action)
        if rec["state"] != "unknown":
            data["agents"][job["worker"]]["updated_at"] = rec["at"]
        campaign.emit(data, "session." + action, **job, receipt=dict(rec))
        self.save(data)
        return dict(token=token, **reply)

    def operation(self, action, token, argument=None):
        with board.lock(self.path):
            data = self.load()
            ctl = data["control"]
            job = active(data)[token]
            binding = ctl["bindings"][token]
            receipts = ctl.setdefault("receipts", {})
            rec = receipts.get(token)
            if action == "record":
                require(rec and argument, "need an existing claim and observation file")
                return self.update(data, token, read(Path(argument)), action)
            route = adapters.expand(self.profile["workers"][job["worker"]])
            require(policy.digest(route) == binding["route"], "worker route changed")
            adapter, reason = adapters.probe(route)
            require(adapter and action in adapter.actions, reason + "; action unavailable")
            req = dict(job, **adapters.public(route))
            if action == "launch":
                require(not rec, "already claimed; recover before retry")
                require(binding["host"] == self.name, "launch belongs to another host")
                item = data["items"][job["item"]]
                require(binding["task"] == task_digest(item), "assignment changed; replan")
                require(not ctl.get("pressure"), "resource pressure")
                require(adapters.supports(route, job["stage"], data["items"][job["item"]]),
                        "worker incompatible")
                require(ctl["runs"][job["item"]]["skills"] == self.skills, "skill registry changed")
                brief = Path(argument).read_text(encoding="utf-8")
                require(brief.strip(), "empty brief")
                req["brief"] = brief
                rec = receipts[token] = dict(state="unknown", host=self.name, brief=policy.digest(brief))
            else:
                require(rec, "no launch receipt")
                require(not rec.get("pending") or action == "status", "inspect interrupted operation")
                if action == "resume":
                    require(rec["state"] == "paused" and not ctl.get("pressure"), "cannot resume")
                if action == "stop":
                    require(rec["state"] in ("live", "paused"), "confirm liveness first")
                req["session"] = rec.get("session")
            if action != "status":
                rec.update(pending=action, intent=uuid4().hex, at=board.utc())
                campaign.emit(data, "session.requested", **job, action=action, host=self.name)
                self.save(data)
            previous = dict(rec)
        # No board lock during potentially long provider I/O.
        reply = getattr(adapter, action)(req)
        with board.lock(self.path):
            data = self.load()
            current = data["control"]["receipts"][token]
            require(current == previous, "observation changed; reconcile")
            return self.update(data, token, reply, action)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", type=Path)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--skills", type=Path)
    p.add_argument("action", choices=(*adapters.ACTIONS, "discover", "plan", "apply", "publish",
                                      "restore", "recover", "record"))
    p.add_argument("args", nargs="*")
    args = p.parse_args()
    profile = read(args.profile) if args.profile else {}
    if args.action == "discover":
        return adapters.discover(profile)
    host = Host(args.root, profile, workflows.discover(args.skills))
    if args.action in (*adapters.ACTIONS, "record"):
        return host.operation(args.action, *args.args)
    with board.lock(host.path):
        if args.action == "restore":
            return host.restore()
        data = host.load()
        if args.action == "recover":
            return host.recover(data)
        if args.action == "publish":
            return dict(revision=host.save(data))
        return host.plan(data, args.action == "apply")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        print(json.dumps(main(), indent=2))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Runtime error: {exc}")
