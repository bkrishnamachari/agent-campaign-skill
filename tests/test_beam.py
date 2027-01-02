import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class BeamTests(unittest.TestCase):
    def test_records(self):
        src = Path(__file__).resolve().parents[1] / "dashboard"
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.json"
            shutil.copy(src / "data.json", data)
            before = json.loads(data.read_text())
            item = next(iter(before["items"]))

            def record(args, ok=True):
                p = subprocess.run([sys.executable, str(src / "board.py"), "--data",
                                    str(data), "beam", item, *args.split()], capture_output=True)
                self.assertEqual(p.returncode == 0, ok, p.stderr)

            record("a Auto beam verified 10 --search")
            record("a Auto beam verified 10 --search")
            record("b Off direct failed 12")
            record("c Required blocked blocked 2 --reason unavailable")
            record("d auto fallback verified 20 --reason timeout --used")
            record("e auto direct verified 1")
            saved = data.read_bytes()
            for args in ("a auto beam failed 1", "f off beam verified 1",
                         "f required fallback verified 2 --reason bad",
                         "f auto fallback verified 2", "f auto direct verified nan",
                         "f off direct failed -1", "f required blocked verified 2 --reason x",
                         "f off direct verified 2 --search"):
                record(args, False)
            self.assertEqual(saved, data.read_bytes())
            after = json.loads(saved)
            self.assertEqual(len(after["campaign"].pop("beam_runs")), 5)
            self.assertEqual(after, before)
