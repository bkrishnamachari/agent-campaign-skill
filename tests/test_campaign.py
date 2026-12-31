"""Exercise the controller in isolated private boards via its public commands."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "dashboard"
URL = "https://example.org/run/"


class Campaign(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.cli("init", "Test", "--cap", "2", tool="board")
        d = self.read()
        d["repos"] = {"arm": {"label":"ARM"}, "rv": {"label":"RV"}}
        d["items"] = {k: dict(title=k, status="todo", repo=r, paths=["lib"], tags=["arith"],
                              checks={"1": dict(text="pass", done=False)}, size="S", weight=1)
                      for k, r in zip("ABC", ["arm", "arm", "rv"])}
        self.write(d)

    def cli(self, *args, tool="campaign", ok=True):
        result = subprocess.run([sys.executable, str(ROOT / (tool + ".py")), "--data", "data.json", *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(ok, result.returncode == 0, (args, result.stdout, result.stderr))
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def read(self, name="data.json"):
        return json.loads((self.root / name).read_text())

    def write(self, data, name="data.json"):
        (self.root / name).write_text(json.dumps(data))

    def assign(self, worker="a"):
        self.cli("propose", "A=" + worker)
        self.cli("apply")
        return self.read("orders.json")[0]["token"]

    def test_atomic_conflicts_and_capacity(self):
        before = self.read()
        for orders in [("A=a", "B=b"), ("A=a", "C=A"), ("A=a", "C=c", "B=b"), ("A=a", "A=b")]:
            self.cli("propose", *orders)
            self.cli("apply", ok=False)
            self.assertEqual(before, self.read())
        self.cli("propose", "A=a", "C=c")
        self.cli("apply")
        self.assertEqual(2, len(self.read("orders.json")))
        self.cli("apply", ok=False)

    def test_dependency_and_pressure(self):
        d = self.read()
        d["items"]["C"]["depends_on"] = ["A"]
        self.write(d)
        self.cli("propose", "C=x", ok=False)
        self.cli("propose", "A=x")
        self.cli("signal", "resource.pressure", "*")
        self.cli("apply", ok=False)
        self.assertFalse(self.read("snapshot.json")["eligible"])
        self.cli("signal", "resource.clear", "*")
        self.assign()

    def test_retry_and_recovery(self):
        t = self.assign()
        self.cli("pass", "A", t, "bad", ok=False)
        self.cli("fail", "A", t, URL + "1")
        self.cli("propose", "A=b", ok=False)
        self.cli("resume", "A", "review", "skip", ok=False)
        self.cli("resume", "A", "implement", "new method")
        new = self.assign("b")
        self.cli("pass", "A", t, URL + "2", ok=False)
        (self.root / "orders.json").unlink()
        self.write({new: {"session": "live"}, "extra": {}}, "obs")
        r = json.loads(self.cli("reconcile", "obs"))
        self.assertEqual(r["active"]["A"]["action"], "adopt")
        self.assertEqual(r["untracked"], ["extra"])
        self.assertEqual(new, self.read("orders.json")[0]["token"])
        self.cli("reopen", "A", "--reason", "late", tool="board", ok=False)
        self.cli("fail", "A", new, URL + "3")
        self.cli("reopen", "A", "--reason", "late", tool="board")
        self.assertFalse(self.read()["control"]["runs"])

    def test_git_reconcile(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        git("init")
        git("-c", "user.name=test", "-c", "user.email=t@example.org",
            "commit", "--allow-empty", "-m", "init")
        token = self.assign()
        for ref, message in (("HEAD", "do not remerge"), ("missing", "missing revision")):
            self.write({token: dict(repo=".", source=ref, target="HEAD")}, "obs")
            self.assertIn(message, self.cli("reconcile", "obs"))

    def test_high_risk_to_verification(self):
        d = self.read()
        d["items"]["A"]["risk"] = "high"
        self.write(d)
        for stage, worker in zip(["plan", "challenge", "implement", "test", "review",
                                  "second-review", "reflect"], ["a", "b", "a", "a", "c", "d", "a"]):
            if stage in ("challenge", "review", "second-review"):
                self.cli("propose", "A=" + ("c" if stage == "second-review" else "a"))
                self.cli("apply", ok=False)
            token = self.assign(worker)
            self.assertEqual(stage, self.read("orders.json")[0]["stage"])
            self.cli("pass", "A", token, URL + stage)
            if stage == "test":
                self.cli("set", "A", "--status", "merged_shared", tool="board", ok=False)
        self.cli("set", "A", "--status", "merged_shared", "--pr", URL + "pr", tool="board")
        self.cli("pass", "A", "1", "--evidence", URL + "check", tool="board")
        args = ["verify", "A", "--commit", "a"*40, "--merge", URL+"merge", "--tests", URL+"tests",
                "--review", URL+"review", "--second-reviewer", "d", "--second-review"]
        self.cli(*args, URL+"wrong", tool="board", ok=False)
        self.cli(*args, URL+"second-review", tool="board")
        self.assertEqual("done", self.read()["items"]["A"]["status"])

    def test_skills(self):
        folder = self.root / "skills" / "proof"
        folder.mkdir(parents=True)
        path = folder / "SKILL.md"
        path.write_text('---\nschedule: {"after":"test","tags":["arith"]}\n---\n')
        self.cli("--skills", "skills", "propose", "A=a")
        self.assertEqual(["implement", "test", "proof", "review", "reflect"],
                         self.read("snapshot.json")["eligible"]["A"]["pipeline"])
        path.write_text(path.read_text() + "changed")
        self.cli("--skills", "skills", "apply", ok=False)
        path.write_text("---\nschedule: invalid\n---")
        self.cli("--skills", "skills", "snapshot", ok=False)

    def test_transfer(self):
        for outcome in ("negative", "positive"):
            self.write(dict(source="A", author="a", technique="rewrite", tags=["arith"],
                            assumptions="nat", outcome=outcome, commit="a"*40, evidence=URL+"x"), "lesson")
            self.cli("learn", outcome, "lesson")
            self.cli("validate", outcome, "A", URL+"y", ok=False)
            self.assertNotIn("C", self.read("snapshot.json")["transfers"])
            self.cli("validate", outcome, "b", URL+"y")
            action = "avoid" if outcome == "negative" else "evaluate"
            self.assertEqual(action, self.read("snapshot.json")["transfers"]["C"][0]["action"])
            self.cli("transfer", outcome, "C", "failed", URL+"z")
            self.cli("transfer", outcome, "C", "success", URL+"q", ok=False)
        self.cli("reopen", "A", "--reason", "changed", tool="board")
        self.cli("snapshot")
        self.assertFalse(self.read("snapshot.json")["transfers"])

    def test_auto_and_journal(self):
        self.cli("schedule", "a", "b")
        self.cli("apply")
        self.assertEqual(["A","C"], [j["item"] for j in self.read("orders.json")])
        log = self.root / "events.ndjson"
        original = log.read_bytes()
        log.write_bytes(original[:-4])
        self.cli("snapshot")
        self.assertEqual(original, log.read_bytes())
        log.write_text("wrong")
        before = self.read()
        self.cli("signal", "resource.pressure", "*", ok=False)
        self.assertEqual(before, self.read())
