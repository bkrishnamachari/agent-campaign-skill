"""One private JSON checkpoint per location with optimistic concurrency."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Protocol
from urllib import request, error, parse

import board
from campaign import require
from policy import digest


class StateStore(Protocol):
    def read(self): ...
    def write(self, data, expected): ...


def encode(data):
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


CONFLICT = "checkpoint conflict; reconcile in a fresh private directory"


class Folder:
    def __init__(self, spec):
        self.path = Path(spec["directory"]) / "checkpoint.json"
        require(self.path.is_absolute() and self.path.parent.is_dir(), "need private checkpoint directory")

    def read(self):
        if not self.path.exists():
            return None, None
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return data, digest(data)

    def write(self, data, expected):
        with board.lock(self.path):
            require(self.read()[1] == expected, CONFLICT)
            board.replace(self.path, encode(data))
            return digest(data)


class Git:
    """Dedicated branch in an initialized private repository. No force pushes."""
    def __init__(self, spec):
        self.remote = spec["remote"]
        if Path(self.remote).exists():
            self.remote = str(Path(self.remote).resolve())
        name = spec["branch"]
        require(name.startswith("campaign/") and not self.remote.startswith("-"),
                "use a dedicated campaign/ branch")
        self.ref = "refs/heads/" + name
        self.git(None, "check-ref-format", self.ref)

    @staticmethod
    def git(cwd, *args):
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, timeout=90,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        require(not r.returncode, "Git checkpoint operation failed; check access and branch tip")
        return r.stdout.decode("utf-8").strip()

    def fetch(self, tmp):
        self.git(tmp, "init", "-q")
        if not self.git(tmp, "ls-remote", "--refs", self.remote, self.ref):
            return None
        self.git(tmp, "fetch", "-q", self.remote, self.ref)
        return self.git(tmp, "rev-parse", "FETCH_HEAD")

    def read(self):
        with tempfile.TemporaryDirectory() as tmp:
            head = self.fetch(tmp)
            if not head:
                return None, None
            return json.loads(self.git(tmp, "show", head + ":checkpoint.json")), head

    def write(self, data, expected):
        with tempfile.TemporaryDirectory() as tmp:
            require(self.fetch(tmp) == expected, CONFLICT)
            if expected:
                self.git(tmp, "checkout", "-q", "--detach", expected)
            (Path(tmp) / "checkpoint.json").write_text(encode(data), encoding="utf-8")
            self.git(tmp, "add", "checkpoint.json")
            self.git(tmp, "-c", "user.name=Campaign", "-c", "user.email=campaign@example.invalid",
                     "commit", "--allow-empty", "-qm", "Checkpoint campaign")
            self.git(tmp, "push", "-q", self.remote, "HEAD:" + self.ref)
            return self.git(tmp, "rev-parse", "HEAD")


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Object:
    """Private HTTPS JSON object supporting conditional PUT and strong ETags."""
    def __init__(self, spec):
        self.url = spec["url"]
        url = parse.urlsplit(self.url)
        require(url.scheme == "https" and url.hostname and not url.username, "expected HTTPS object")
        self.headers = {"Content-Type": "application/json"}
        if "token_env" in spec:
            self.headers["Authorization"] = "Bearer " + os.environ[spec["token_env"]]
        self.client = request.build_opener(NoRedirect)

    def call(self, payload=None, **conditions):
        req = request.Request(self.url, data=payload, method="GET" if payload is None else "PUT",
                              headers={**self.headers, **conditions})
        try:
            with self.client.open(req, timeout=60) as response:
                tag = response.headers.get("ETag", "")
                require(len(tag) >= 2 and tag.startswith('"') and tag.endswith('"'),
                        "missing strong ETag; inspect remote before continuing")
                return response.read(), tag
        except error.HTTPError as exc:
            if exc.code == 404 and payload is None:
                return None, None
            raise ValueError(CONFLICT if exc.code in (409, 412) else "object access failed") from None

    def read(self):
        body, rev = self.call()
        return (json.loads(body) if rev else None), rev

    def write(self, data, expected):
        headers = {"If-Match": expected} if expected else {"If-None-Match": "*"}
        return self.call(encode(data).encode(), **headers)[1]


def open_store(spec):
    return {"folder": Folder, "git": Git, "https": Object}[spec["kind"]](spec)
