import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).resolve().parents[1] / "starter/inventory.py"


class BatchProcess(unittest.TestCase):
    def test_real_process_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            good = "record with spaces.json"
            (cwd / good).write_text('{"id":"R2","note":"private note"}')
            (cwd / "broken").write_text("{")
            (cwd / "shape").write_text('{"id": 12}')
            (cwd / "bytes").write_bytes(b"\xff")
            for args, expected in [([], 0), ([good, good], 0),
                                   (["missing", good, "broken", "bytes", "shape", good], 1)]:
                run = subprocess.run([sys.executable, "-B", str(APP), *args], cwd=cwd,
                                     text=True, capture_output=True, timeout=5)
                self.assertEqual(run.returncode, expected)
                self.assertNotIn("private note", run.stdout + run.stderr)
                self.assertEqual([json.loads(line) for line in run.stdout.splitlines()],
                                 [{"path": p, "ok": True, "id": "R2"} if p == good
                                  else {"path": p, "ok": False} for p in args])


if __name__ == "__main__":
    unittest.main()
