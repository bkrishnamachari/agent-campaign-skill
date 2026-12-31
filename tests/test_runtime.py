"""Exercise host operations without provider credentials or production services."""
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1] / "dashboard"
sys.path.insert(0, str(ROOT))
import stores


class Runtime(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.a, self.b = self.base/"a", self.base/"b"
        self.a.mkdir()
        self.b.mkdir()
        self.profile = dict(host="one", workers={
            "builder": dict(adapter="native", provider="A", model="x", stages=["implement"]),
            "judge": dict(adapter="native", provider="B", model="y", stages=["review"])})
        self.data = dict(campaign=dict(title="demo", started_at="2026-01-01T00:00:00Z", cap=2),
                         agents={}, repos={"R": {"label":"R"}}, log=[], usage={}, items={
                             "A":dict(repo="R", title="demo", size="S", weight=1, status="todo",
                                      checks={"1": {"text":"ok", "done":False}})})
        self.write()
        (self.base / "brief").write_text("hello from a private brief")

    def write(self):
        (self.a/"data.json").write_text(json.dumps(self.data))

    def run_cli(self, *args, root=None, ok=True, tool="runtime"):
        profile = self.base / "host.json"
        profile.write_text(json.dumps(self.profile))
        cmd = [sys.executable, str(ROOT / (tool + ".py"))]
        cmd += ["--profile", str(profile)] if tool == "runtime" else ["--data", "data.json"]
        result = subprocess.run(cmd + list(args), cwd=root or self.a, text=True, capture_output=True)
        self.assertEqual(ok, result.returncode == 0, (args, result.stdout, result.stderr))
        self.assertNotIn("Traceback", result.stderr)
        return json.loads(result.stdout) if ok else result.stderr

    def assign(self, root=None):
        self.run_cli("plan", root=root)
        return self.run_cli("apply", root=root)[0]["token"]

    def launch(self, token, **kwargs):
        return self.run_cli("launch", token, str(self.base / "brief"), **kwargs)

    def observe(self, token, state, **kwargs):
        path = self.base / "reply"
        path.write_text(json.dumps(dict(state=state, session="session1")))
        return self.run_cli("record", token, str(path), **kwargs)

    def test_native_and_evidence(self):
        token = self.assign()
        self.run_cli("pass", "A", token, "https://example.org/1", tool="campaign", ok=False)
        self.assertEqual(json.loads(self.launch(token)["output"])["model"], "x")
        self.launch(token, ok=False)
        self.observe(token, "live")
        self.run_cli("fail", "A", token, "https://example.org/1", tool="campaign", ok=False)
        self.observe(token, "completed")
        self.run_cli("pass", "A", token, "https://example.org/1", tool="campaign")
        self.assertFalse(self.run_cli("plan")["proposal"]["orders"])
        self.assertNotIn("private brief", (self.a/"data.json").read_text())

    def test_filtered_and_changed_routes(self):
        self.data["items"]["A"]["requires"] = ["lean"]
        self.write()
        route = self.profile["workers"]["builder"]
        self.assertFalse(self.run_cli("plan")["proposal"]["orders"])
        route.update(capabilities=["lean"])
        self.assertEqual(len(self.run_cli("plan")["proposal"]["orders"]), 1)
        self.run_cli("apply", tool="campaign", ok=False)
        route["model"] = "different"
        self.run_cli("apply", ok=False)
        token = self.assign()
        route["model"] = "moved"
        self.launch(token, ok=False)

    def test_missing_command(self):
        self.profile["workers"]["builder"] = dict(adapter="command", cwd=str(self.base),
                                                  argv=["missing-agent-xyz"])
        view = self.run_cli("plan")
        self.assertFalse(view["proposal"]["orders"])
        self.assertFalse(view["capabilities"]["workers"]["builder"]["available"])

    def test_heterogeneous_workers(self):
        self.data["items"]["B"] = dict(self.data["items"]["A"], requires=["native"])
        self.write()
        self.profile["workers"]["builder"]["capabilities"] = ["native"]
        self.profile["workers"] = dict(local=dict(adapter="command", provider="local", model="test",
            cwd=str(self.base), argv=[sys.executable, "-c",
                "import sys;print(sys.argv[1],sys.stdin.read())", "{model}"]),
            **self.profile["workers"])
        self.run_cli("plan")
        jobs = self.run_cli("apply")
        self.assertEqual(["local", "builder"], [j["worker"] for j in jobs])
        self.assertEqual(self.launch(jobs[0]["token"])["output"].strip(),
                         "test hello from a private brief")
        self.assertEqual(self.launch(jobs[1]["token"])["state"], "unknown")

    def test_lifecycle(self):
        script = """import sys,json
r=json.load(sys.stdin)
s={"launch":"live","status":"paused","resume":"live","stop":"stopped","collect":"stopped"}
print(json.dumps(dict(state=s[r['action']],session="id",output="report")))
"""
        self.profile["workers"]["builder"].update(adapter="driver", cwd=str(self.base),
                                                 argv=[sys.executable, "-c", script])
        t = self.assign()
        self.assertEqual(self.launch(t)["state"], "live")
        self.run_cli("resume", t, ok=False)
        for action, state in [("status", "paused"), ("resume", "live"), ("stop", "stopped"),
                              ("collect", "stopped")]:
            self.assertEqual(self.run_cli(action, t)["state"], state)
        self.assertNotIn("report", (self.a/"data.json").read_text())

    def test_interruption(self):
        self.profile["workers"]["builder"].update(adapter="driver", cwd=str(self.base),
                                                 argv=[sys.executable, "-c", "exit(1)"])
        t = self.assign()
        self.launch(t, ok=False)
        self.assertEqual(self.run_cli("recover")["active"]["A"]["receipt"]["pending"], "launch")
        self.assertIn("already claimed", self.launch(t, ok=False))
        self.observe(t, "stopped")
        self.run_cli("fail", "A", t, "https://example.org/1", tool="campaign")

    def test_transfer_and_conflict(self):
        self.profile["store"] = dict(kind="folder", directory=str(self.base))
        token = self.assign()
        self.run_cli("restore", root=self.b)
        self.launch(token)
        self.assertIn("conflict", self.launch(token, root=self.b, ok=False))
        self.run_cli("restore", root=self.a, ok=False)
        self.profile["host"] = "two"
        c = self.base / "c"
        c.mkdir()
        report = self.run_cli("restore", root=c)
        self.assertEqual(report["active"]["A"]["receipt"]["host"], "one")
        self.observe(token, "completed", root=c)
        self.run_cli("pass", "A", token, "https://example.org/r", root=c, tool="campaign")
        self.profile["workers"]["judge"]["stages"].append("test")
        new = self.assign(root=c)
        self.assertNotEqual(new, token)
        self.assertEqual(json.loads(self.launch(new, root=c)["output"])["provider"], "B")
        self.profile.pop("store")
        self.run_cli("publish", root=c, ok=False)

    @unittest.skipUnless(shutil.which("git"), "optional Git")
    def test_private_git(self):
        remote = self.base/"bare"
        subprocess.run(["git", "init", "--bare", "-q", remote], check=True)
        self.profile["store"] = dict(kind="git", remote=str(remote), branch="campaign/test")
        self.run_cli("publish")
        self.run_cli("restore", root=self.b)
        t = self.assign()
        self.launch(t)
        self.run_cli("publish", root=self.b, ok=False)
        self.assertEqual(stores.Git(self.profile["store"]).read()[0]["control"]["receipts"][t]["host"], "one")

    def test_https_preconditions(self):
        store = stores.Object(dict(url="https://example.org/private", kind="https"))
        response = io.BytesIO(b'{"x":1}')
        response.headers = {"ETag": '"1"'}
        store.client.open = Mock(return_value=response)
        self.assertEqual(store.read(), ({"x":1}, '"1"'))
        updated = io.BytesIO(b"")
        updated.headers = {"ETag": '"2"'}
        store.client.open.return_value = updated
        self.assertEqual(store.write({"x": 2}, '"1"'), '"2"')
        sent = store.client.open.call_args.args[0]
        self.assertEqual(sent.get_method(), "PUT")
        self.assertEqual(json.loads(sent.data), {"x": 2})
        for expected, header, value in [(None, "If-none-match", "*"), ('"1"', "If-match", '"1"')]:
            store.client.open.side_effect = HTTPError(store.url, 412, "conflict", {}, None)
            with self.assertRaisesRegex(ValueError, "conflict"):
                store.write({}, expected)
            self.assertEqual(store.client.open.call_args.args[0].headers[header], value)

    def test_presets_and_no_auto_selection(self):
        import adapters
        from unittest.mock import patch
        # No vendor software runs. Substitute the child process, keep CLI wiring.
        self.assertFalse(adapters.discover({})["workers"])
        for cli in ("claude", "codex", "gemini", "ollama", "opencode"):
            route = adapters.expand(dict(preset=cli, model="sample", cwd=str(self.base)))
            with patch("shutil.which", return_value="test"), patch("subprocess.run") as run:
                run.return_value = subprocess.CompletedProcess([], 0, stdout="ok")
                adapter, _ = adapters.probe(route)
                reply = adapter.launch({"brief": "private"})
                self.assertEqual(reply["state"], "completed")
                argv = run.call_args.args[0]
                self.assertEqual(argv[0], cli)
                self.assertIn("sample", argv)
                self.assertNotIn("private", argv)
                self.assertEqual(run.call_args.kwargs["input"], "private")

    def test_shared_worktree(self):
        self.data["items"]["B"] = dict(self.data["items"]["A"])
        self.write()
        for route in self.profile["workers"].values():
            route.update(adapter="command", stages=["implement"], cwd=str(self.base),
                         argv=[sys.executable, "{model}"])
        self.assertEqual(len(self.run_cli("plan")["proposal"]["orders"]), 1)

    def test_receipt_recovery_across_processes(self):
        self.profile["workers"]["builder"].update(adapter="command", cwd=str(self.base),
            argv=[sys.executable, "-c", "open('launches','a').write('x')", "{model}"])
        token = self.assign()
        cmd = [sys.executable, str(ROOT/"runtime.py"), "--profile", str(self.base/"host.json"),
               "launch", token, str(self.base/"brief")]
        jobs = [subprocess.Popen(cmd, cwd=self.a, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                for _ in range(2)]
        for proc in jobs:
            proc.communicate(timeout=30)
        self.assertEqual(sorted(p.returncode for p in jobs), [0, 1])
        self.assertEqual((self.base/"launches").read_text(), "x")
