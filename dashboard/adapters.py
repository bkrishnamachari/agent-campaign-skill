"""Host-local worker routes. No imports from a model vendor or a campaign board."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Protocol

from campaign import require

STATES = {"live", "completed", "stopped", "failed", "paused", "unknown"}
ACTIONS = ("launch", "status", "resume", "stop", "collect")


# Optional non-interactive CLI templates. Only explicit profile choices run.
PRESETS = {
    "claude": ["claude", "-p", "--model", "{model}"],
    "codex": ["codex", "exec", "--model", "{model}", "-"],
    "gemini": ["gemini", "--model", "{model}", "-p", "Follow the supplied task brief."],
    "ollama": ["ollama", "run", "{model}"],
    "opencode": ["opencode", "run", "--model", "{model}"],
}


def expand(route):
    if "preset" not in route:
        return route
    require(route["preset"] in PRESETS and "argv" not in route
            and route.get("adapter", "command") == "command", "invalid CLI preset")
    return dict(route, adapter="command", argv=PRESETS[route["preset"]])


class AgentAdapter(Protocol):
    def launch(self, request): ...
    def status(self, request): ...
    def resume(self, request): ...
    def stop(self, request): ...
    def collect(self, request): ...


def validate(reply):
    require(isinstance(reply, dict) and reply.get("state") in STATES,
            "expected a session state from the adapter")
    require(set(reply) <= {"session", "state", "output"} and
            all(isinstance(x, str) for x in reply.values()), "invalid adapter fields")
    if reply["state"] in ("live", "paused"):
        require(reply.get("session", "").strip(), "missing session id")
    return reply


class Native:
    """Host API bridge. Only the enclosing host can perform these operations."""
    actions = ("launch",)

    def launch(self, request):
        return {"state": "unknown", "output": json.dumps(request, ensure_ascii=False)}


class Command:
    """One-shot non-interactive CLI. The model and effort are optional argv slots."""
    actions = ("launch",)

    def __init__(self, route):
        self.route = route

    def run(self, payload):
        route = self.route
        cmd = [route.get(x[1:-1], x) if x in ("{model}", "{effort}") else x
               for x in route["argv"]]
        # No shell, no interpolation of board content, no automatic credential forwarding.
        env = {k: os.environ[k] for k in ("PATH", "LANG", "SYSTEMROOT", "TMPDIR",
                                        *route.get("env", [])) if k in os.environ}
        return subprocess.run(cmd, input=payload, text=True, encoding="utf-8", env=env,
                              cwd=route["cwd"], capture_output=True, timeout=route.get("timeout", 900))

    def launch(self, request):
        result = self.run(request["brief"])
        return dict(state="failed" if result.returncode else "completed",
                    output=result.stdout if not result.returncode else result.stderr)


class Driver(Command):
    """JSON over stdin/stdout for a provider with durable session IDs."""
    actions = ACTIONS

    def call(self, action, request):
        result = self.run(json.dumps(dict(action=action, **request)))
        require(result.returncode == 0, "driver failed; inspect host before retry")
        return validate(json.loads(result.stdout))

    def launch(self, request):
        return self.call("launch", request)

    def status(self, request):
        return self.call("status", request)

    def stop(self, request):
        return self.call("stop", request)

    def resume(self, request):
        return self.call("resume", request)

    def collect(self, request):
        return self.call("collect", request)


def strings(values):
    return isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)


def probe(route):
    kind = route["adapter"]
    if kind == "native":
        return Native(), "host handoff only"
    require(kind in ("command", "driver"), "unknown adapter")
    args = route["argv"]
    for key in ("model", "effort", "provider"):
        if key in route:
            require(isinstance(route[key], str) and route[key].strip()
                    and not route[key].startswith("-"), "invalid " + key)
    require(strings(args) and args and strings(route.get("env", [])), "invalid command")
    for field in ("model", "effort"):
        if "{" + field + "}" in args:
            require(route.get(field), "missing " + field)
        elif kind == "command":
            require(field not in route, "add an argv placeholder for " + field)
    require(type(route.get("timeout", 900)) is int and route.get("timeout", 900) > 0,
            "invalid timeout")
    if not Path(route["cwd"]).is_absolute() or not Path(route["cwd"]).is_dir():
        return None, "need an absolute, existing worker directory"
    if not shutil.which(args[0]):
        return None, "executable missing"
    if any(k not in os.environ for k in route.get("env", [])):
        return None, "required environment missing"
    return (Driver if kind == "driver" else Command)(route), "detected, access unverified"


def supports(route, stage, item):
    return (stage in route.get("stages", [stage]) and
            item["repo"] in route.get("repos", [item["repo"]]) and
            set(item.get("requires", [])) <= set(route.get("capabilities", [])))


def discover(profile):
    workers = {}
    for name, route in profile.get("workers", {}).items():
        for field in ("stages", "repos", "capabilities"):
            require(strings(route.get(field, [])), "invalid route " + field)
        route = expand(route)
        adapter, reason = probe(route)
        workers[name] = dict(available=bool(adapter), reason=reason,
                             actions=list(adapter.actions) if adapter else [],
                             **public(route))
    return dict(host=profile.get("host"), python=True, git=bool(shutil.which("git")),
                ci_hint=bool(os.getenv("CI")), scheduler=profile.get("scheduler", "unconfirmed"),
                store=profile.get("store", {}).get("kind", "local"), workers=workers,
                detected=sorted(name for name in PRESETS
                                if shutil.which(name)))


def public(route):
    return {k: route[k] for k in ("adapter", "provider", "model", "effort", "preset") if k in route}
