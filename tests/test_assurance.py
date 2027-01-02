import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dashboard"))
import assurance


class Certificates(unittest.TestCase):
    def test_checker(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            path = Path(folder).resolve().relative_to(Path.cwd()) / "manifest.json"
            source = Path(folder).resolve().relative_to(Path.cwd()) / "Spec.lean"
            source.write_text("def P := True")
            path.write_text(json.dumps(dict(sources=[str(source)], imports=["Cert"],
                proof=["C.p", "P"], witness=["C.w", "P"], coverage=["C.c", "P"],
                mutants={"zero": ["C.m", "P"]})))
            pin = assurance.digest([str(path), str(source)])
            report = "\n".join(f"'C.{k}' does not depend on any axioms" for k in "pwcm")
            def run(cmd, **kw):
                self.assertIn("example : P := @C.m", Path(cmd[-1]).read_text())
                return subprocess.CompletedProcess(cmd, 0, report)
            with patch("assurance.subprocess.run", side_effect=run), patch("builtins.print"):
                assurance.check(str(path), pin)
                report = report.replace("'C.w' does not depend on any axioms",
                                        "'C.w' depends on axioms: [sorryAx]")
                with self.assertRaises(ValueError):
                    assurance.check(str(path), pin)
                source.write_text("def P := False")
                with self.assertRaisesRegex(ValueError, "changed"):
                    assurance.check(str(path), pin)
