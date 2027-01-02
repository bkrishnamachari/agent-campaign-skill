import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "dashboard"
sys.path.insert(0, str(ROOT))
import policy

URL = "https://example.org/pr/1"
PROOF = f"--commit {'a'*40} --merge {URL}/merge --review {URL}/review --tests {URL}/test"
AUDIT = f"audit --auditor fresh --report {URL}/audit --green r={URL}/ci"


class Board(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.json"
        self.cmd("init Test --mode light")
        self.d = self.read()
        self.d["repos"]["r"] = {"label": "R"}
        self.d["items"]["A"] = dict(repo="r", status="todo", size="S", weight=1, title="Task",
                                    checks={"x": {"text": "works", "done": False}})
        self.write()

    def write(self):
        self.path.write_text(json.dumps(self.d))

    def read(self):
        return json.loads(self.path.read_text())

    def cmd(self, args, fail=False):
        before = self.path.read_bytes() if self.path.exists() else None
        result = subprocess.run([sys.executable, str(ROOT / "board.py"), "--data", str(self.path),
                                 *args.split()], text=True, capture_output=True)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(bool(result.returncode), fail, (args, result.stderr, result.stdout))
        if fail:
            self.assertEqual(self.path.read_bytes(), before)
        return result.stdout

    def test_assurance(self):
        self.prepare()
        record = self.path.with_name("record.json")
        cmd = f"assure A return {record}"
        row = dict(domain="all bytes", spec_sha256="a"*64, commit="b"*40, proof=URL,
                   witness=URL, samples=URL, semantics=URL, human_review=URL,
                   mutants={"wrong": dict(outcome="survived", evidence=URL)})
        def submit(fail=False):
            record.write_text(json.dumps(row))
            self.cmd(cmd, fail)
        submit()
        self.cmd("verify A " + PROOF, True)
        row.update(commit="a"*40, coverage=URL)
        submit()
        self.cmd("verify A " + PROOF, True)
        row["mutants"]["wrong"]["outcome"] = "killed"
        row.pop("coverage")
        submit()
        self.cmd("verify A " + PROOF, True)
        row.update(coverage=URL, commit="b"*40)
        submit()
        self.cmd("verify A " + PROOF, True)
        row.update(commit="a"*40)
        submit()
        self.cmd("verify A " + PROOF)
        self.cmd("reopen A --reason regression")
        reset = self.read()["items"]["A"]["assurance"]["return"]
        self.assertNotIn("proof", reset)
        self.assertEqual(reset["mutants"], {"wrong": None})
        row.update(domain="only zero")
        submit(True)
        row.update(domain="all bytes", mutants=[])
        submit(True)
        row.update(mutants={})
        submit(True)

    def prepare(self, key="A"):
        self.cmd(f"pass {key} x --evidence {URL}")
        self.cmd(f"set {key} --status merged_shared --agent B --reviewer R --pr {URL}")

    def test_ci_samples(self):
        def job(n, start, end):
            return dict(databaseId=n, name=f"job {n}", status="completed", conclusion="success",
                        startedAt=f"2026-01-01T00:00:{start:02}Z", completedAt=f"2026-01-01T00:00:{end:02}Z")
        a, b = self.path.parent / "a", self.path.parent / "b"
        c = self.path.parent / "c"
        run = dict(url=URL, status="completed", conclusion="success", headSha="a"*40,
                   jobs=[job(1, 0, 12), job(2, 3, 17)])
        a.write_text(json.dumps(run))
        b.write_text(json.dumps(dict(run, url=URL+"2", headSha="b"*40,
                                     jobs=[job(3, 0, 10), dict(databaseId=5, status="completed",
                                                                conclusion="skipped")])))
        new = dict(run, url=URL+"3", headSha="b"*40, jobs=[job(4, 2, 11)], conclusion="failure")
        c.write_text(json.dumps(new))
        command = f"ci r --before {a} --after {b} --after {c} --head " + "b"*40
        output = self.cmd(command)
        self.assertIn("17s → 11s (-6s)", output)
        self.assertIn("26s → 19s (-7s)", output)
        sample = self.read()["log"][-1]["samples"][1]
        self.assertEqual((sample["last"], sample["skipped"]), ("job 4", 1))
        self.assertEqual(sample["runs"][1]["conclusion"], "failure")
        self.assertEqual(self.read()["items"], self.d["items"])
        self.cmd(command + f" --before {a}", True)
        self.cmd(command.replace("b"*40, "c"*40), True)
        for patch in (dict(jobs=[]), dict(jobs=[job(4, 11, 1)]), dict(jobs=[job(1, 0, 1)]*2),
                      dict(headSha="c"*40), dict(status="queued"), dict(url="javascript:alert(1)"),
                      dict(jobs=[dict(job(4, 0, 10), completedAt=None)])):
            c.write_text(json.dumps(dict(new, **patch)))
            self.cmd(command, True)

    def test_no_premature_completion(self):
        self.cmd("finish", True)
        self.cmd(f"pass A x --evidence {URL}")
        self.cmd("verify A " + PROOF, True)
        self.cmd("set A --status merged_shared")
        self.cmd("verify A " + PROOF, True)
        self.cmd(f"set A --agent B --reviewer b --pr {URL}")
        self.cmd("verify A " + PROOF, True)
        self.cmd("set A --reviewer R")
        self.cmd("verify A " + PROOF.replace("https:", "http:"), True)
        self.cmd("verify A " + PROOF.replace("a"*40, "bad"), True)

    def test_high_risk(self):
        self.d["items"]["A"]["risk"] = "high"
        self.write()
        self.prepare()
        self.cmd("verify A " + PROOF, True)
        self.cmd("verify A " + PROOF + f" --second-reviewer R --second-review {URL}/two", True)
        self.cmd("verify A " + PROOF + f" --second-reviewer S --second-review {URL}/two")

    def test_audit(self):
        self.prepare()
        self.cmd(AUDIT, True)
        self.cmd("verify A " + PROOF)
        self.assertIn("99.9% done", self.cmd("summary"))
        self.cmd("finish", True)
        self.cmd(AUDIT.replace("fresh", "B"), True)
        self.cmd(AUDIT.replace("r=", "wrong="), True)
        self.cmd(AUDIT)
        self.assertIn("100.0% done", self.cmd("summary"))
        self.cmd("finish")
        self.cmd("set A --status blocked --ask broken", True)
        self.d = self.read()
        self.d["items"]["A"]["title"] = "Changed"
        self.write()
        self.cmd("validate", True)

    def test_auditor_registration(self):
        self.prepare()
        self.cmd("verify A " + PROOF)
        self.cmd("agent worker --role builder")
        self.cmd("agent worker --role auditor", True)
        self.cmd("agent fresh --role auditor")
        self.cmd("agent fresh --role reviewer", True)
        self.cmd("agent fresh --stop")
        self.cmd(AUDIT)

    def test_resume(self):
        self.cmd("set A --status needs_user --ask decision")
        self.cmd("finish")
        self.cmd("watch")
        self.cmd("set A --status in_progress")
        self.assertNotIn("as_of", self.read()["campaign"])
        self.assertIn("Missing coordinator", self.cmd("watch", True))
        self.cmd("set A --status needs_user --ask decision")
        self.cmd("finish")
        self.cmd("agent owner --role coordinator")
        self.assertNotIn("as_of", self.read()["campaign"])

    def test_pass_starts_work(self):
        self.cmd(f"pass A x --evidence {URL} --at 2099-12-25T00:00:00Z", True)
        self.cmd(f"pass A x --evidence {URL}")
        self.assertEqual(self.read()["items"]["A"]["status"], "in_progress")
        self.assertNotIn("build A", self.cmd("summary"))

    def test_cascade(self):
        self.d["items"]["D"] = dict(self.d["items"]["A"], depends_on=["A"])
        self.write()
        self.prepare("D")
        self.cmd("verify D " + PROOF, True)
        self.prepare()
        self.cmd("verify A " + PROOF)
        self.cmd("verify D " + PROOF)
        self.cmd(AUDIT)
        self.cmd("finish")
        self.cmd("reopen A --reason regression")
        d = self.read()
        self.assertNotIn("audit", d["campaign"])
        self.assertNotIn("as_of", d["campaign"])
        self.assertTrue(d["campaign"]["past_audits"])
        for i in d["items"].values():
            self.assertFalse(i["checks"]["x"]["done"])
            self.assertNotIn("verified_at", i)
            self.assertIn("verification", i["history"][0])
        self.assertIn("0.0% done", self.cmd("summary"))

    def test_capacity_and_priority(self):
        self.cmd("agent C --role coordinator")
        self.assertIn("build A", self.cmd("summary"))
        self.cmd("set A --status in_review")
        self.assertIn("review A", self.cmd("summary"))
        self.cmd("agent R --role reviewer")
        self.cmd("agent B --role builder", True)
        self.cmd("agent R --stop")
        self.cmd("agent B --role builder")
        self.cmd("step A x 0.25")
        self.cmd("step A x 0.25", True)
        self.cmd("step A x 0.75")
        self.cmd("step A x 0.5", True)

    def test_independent_monitor(self):
        self.path.with_suffix(".json.lock").touch()
        self.assertIn("Missing coordinator", self.cmd("watch", True))
        time = "2026-01-01T00:00:00Z"
        self.d["campaign"]["started_at"] = time
        self.d["agents"]["C"] = dict(role="coordinator", updated_at=time)
        self.d["items"]["A"]["status"] = "in_progress"
        alerts = lambda t: " ".join(policy.watch(self.d, "2026-01-01T"+t+":00Z"))
        self.assertFalse(alerts("00:14"))
        self.assertIn("check job", alerts("00:15"))
        self.assertIn("replace", alerts("00:30"))
        self.d["agents"]["C"]["updated_at"] = "2026-01-01T00:45:00Z"
        self.assertEqual(alerts("00:45"), "A: no progress for 45 min, diagnose")
        self.assertIn("escalate", alerts("01:00"))
        self.d["campaign"]["thresholds"] = dict(diagnose=70, escalate=90)
        self.assertNotIn("progress", alerts("01:00"))

    def test_sample(self):
        data = json.loads((ROOT / "data.json").read_text())
        self.assertFalse(list(policy.issues(data)))
        self.assertFalse(list(policy.watch(data, "2026-12-25T00:00:00Z")))
        self.assertEqual((ROOT / "data.js").read_text(), "window.CAMPAIGN_DATA = " +
                         json.dumps(data, ensure_ascii=False, indent=1) + ";\n")


    def mono(self):
        self.d["campaign"].update(mode="monorepo", cap=6)
        self.d.update(json.loads((ROOT.parent / "examples/monorepo.json").read_text()))
        self.write()

    def test_monorepo_queue(self):
        self.mono()
        self.assertIn("build P1", self.cmd("summary"))
        self.assertNotIn("build P4", self.cmd("summary"))
        self.cmd("set P1 --status in_progress --agent B")
        self.cmd("set P1 --status in_progress --agent other", True)
        self.cmd("set P4 --status in_progress", True)
        self.cmd("step P2 1 0.25", True)
        self.cmd(f"pass P3 1 --evidence {URL}", True)
        self.cmd("set P1 --status merged_shared --agent B --reviewer R --pr " + URL)
        for n in ("1", "2"):
            self.cmd(f"pass P1 {n} --evidence {URL}")
        self.cmd(f"verify P1 {PROOF} --second-reviewer S --second-review {URL}/two")
        summary = self.cmd("summary")
        for key in ("P2", "P3", "P4"):
            self.assertIn("build " + key, summary)
            self.cmd(f"set {key} --status in_progress")
        self.assertIn("Contracts: 100.0%", summary)
        self.cmd("reopen P1 --reason failed")
        items = self.read()["items"]
        self.assertEqual(items["P2"]["status"], "blocked")
        self.assertEqual(items["P3"]["status"], "blocked")
        self.assertEqual(items["P4"]["status"], "in_progress")

    def test_monorepo_validation(self):
        self.mono()
        first = self.d["items"]["P1"]
        first["depends_on"] = ["P5"]
        self.write()
        self.cmd("validate", True)
        first["depends_on"] = []
        for path in ("../a", "/foo", "src/*", "src//api", ".", ""):
            first["paths"] = [path]
            self.write()
            self.cmd("validate", True)
        first["paths"] = ["src"]
        self.d["repos"]["other"] = {"label":"Second"}
        self.write()
        self.cmd("validate", True)
        self.assertTrue(policy.overlaps(["src"], ["src/a"]))
        self.assertFalse(policy.overlaps(["src"], ["src2"]))

    def test_simultaneous_claims(self):
        self.mono()
        commands = [[sys.executable, str(ROOT / "board.py"), "--data", str(self.path),
                     "set", k, "--status", "in_progress"] for k in ("P1","P4")]
        jobs = [subprocess.Popen(c, stderr=subprocess.PIPE, text=True) for c in commands]
        results = [job.communicate(timeout=15)[1] for job in jobs]
        self.assertEqual(sorted(j.returncode for j in jobs), [0, 1])
        self.assertIn("overlap", "".join(results))
        self.cmd("validate")

    def test_large_inventory(self):
        self.mono()
        item = self.d["items"]["P1"]
        self.d["items"] = {str(n): dict(item, paths=[f"src/{n}"], workstream=f"pkg-{n%50}",
                                       depends_on=[str(n-1)] if n else []) for n in range(2500)}
        self.write()
        self.assertIn("build 0", self.cmd("summary"))

    def search(self, direction="min"):
        self.cmd("set A --status in_progress --agent B --note private")
        self.cmd("agent J --role coordinator")
        self.proof = f"--judge J --commit {'a'*40} --evidence {URL}"
        self.cmd(f"explore A --metric ms --direction {direction} --constraints safe "
                 f"--harness {URL} --score 10 {self.proof}")
        self.cmd("agent W --role builder --item A")
        self.cmd("attempt A first --worker W --branch try1 --target 8")

    def test_referee_and_private_handoff(self):
        self.search()
        for c, r in (("no", "yes"), ("yes", "no"), ("yes", "yes")):
            self.cmd(f"referee A first --judge J --calibrated {c} --repeating {r} --reason private")
            alerts = list(policy.watch(self.read(), self.read()["agents"]["W"]["updated_at"]))
            self.assertEqual(any("plateau" in a for a in alerts), c == r == "yes")
        self.cmd("agent W --stop", True)
        self.cmd("retire A first")
        self.cmd("attempt A same --worker W --branch try2 --fresh-from first", True)
        self.cmd("agent W --stop")
        self.cmd("agent N --role builder --item A")
        self.cmd("attempt A new --worker N --branch try2 --fresh-from first")
        before = self.read()
        brief = self.cmd("handoff A new")
        self.assertEqual(before, self.read())
        self.assertNotIn("private", brief)
        self.assertNotIn(URL, brief)
        self.assertEqual(json.loads(brief)["checks"], ["works"])
        self.cmd("checkpoint A first --score 1 " + self.proof, True)

    def test_parallel_search(self):
        self.search("max")
        self.cmd("agent X --role builder --item A", True)
        self.d = self.read()
        self.d["campaign"]["cap"] = 3
        self.write()
        self.cmd("agent X --role builder --item A")
        self.cmd("attempt A dup --worker X --branch try1", True)
        self.cmd("attempt A next --worker X --branch try2")
        self.cmd("referee A first --judge J --calibrated yes --repeating yes --reason sweep")
        self.cmd("checkpoint A first --score 12 --tokens 300 " + self.proof.replace("a"*40, "b"*40))
        self.cmd("checkpoint A next --score 11 " + self.proof)
        self.cmd("checkpoint A next --score 12 " + self.proof)
        self.cmd("retire A next")
        self.cmd("attempt A last --worker X --branch try3")
        self.assertEqual(json.loads(self.cmd("handoff A last"))["seed"], "b"*40)
        item = self.read()["items"]["A"]
        self.assertNotIn("decision", item["search"]["attempts"]["first"])
        self.assertFalse(item["checks"]["x"]["done"])
        self.cmd("set A --status in_review", True)
        self.cmd("reopen A --reason changed")
        item = self.read()["items"]["A"]
        self.assertNotIn("search", item)
        self.assertIn("ended", item["history"][0]["search"]["attempts"]["last"])

    def test_evaluation_guards(self):
        self.search()
        for bad in ("--score nan", "--score inf", "--score 9 --tokens 0"):
            self.cmd(f"checkpoint A first {bad} {self.proof}", True)
        for old, new in (("https:", "http:"), ("a"*40, "bad"), ("J", "W")):
            self.cmd("checkpoint A first --score 9 " + self.proof.replace(old, new), True)
        self.cmd("set A --agent J", True)
        self.cmd("referee A first --judge W --calibrated yes --repeating yes --reason sweep", True)
        self.cmd("retire A first")
        self.prepare()
        self.cmd("set A --reviewer w")
        self.cmd("verify A " + PROOF, True)
        self.cmd("set A --reviewer R")
        self.cmd("verify A " + PROOF)

    def test_independence_survives_reopen(self):
        self.search()
        self.cmd("referee A first --judge J --calibrated yes --repeating yes --reason sweep")
        self.cmd("retire A first")
        self.cmd("agent W --stop")
        self.cmd("agent B --role builder --item A")
        self.cmd("attempt A second --worker B --branch try2 --fresh-from first", True)
        self.cmd("agent B --stop")
        self.cmd("reopen A --reason regression")
        self.cmd("set A --status in_progress --agent New")
        self.cmd("agent W --role reviewer")
        for name in ["W", "B"]:
            self.cmd(f"agent {name} --role reviewer")
            self.cmd(f"explore A --metric ms --direction min --constraints safe --harness {URL} "
                     f"--score 10 " + self.proof.replace("J", name), True)
            self.cmd(f"agent {name} --stop")
        self.prepare()
        self.cmd("set A --reviewer W")
        self.cmd("verify A " + PROOF, True)
        self.cmd("set A --reviewer R")
        self.cmd("verify A " + PROOF)
