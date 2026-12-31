"""Offline tests only; no external actions or personal data."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "1317-Hz.sh"
SPEC = json.loads(Path(__file__).with_name("gate.tm.json").read_text())

def invoke(*args):
    return subprocess.check_output(["sh", str(G), *args], timeout=10)

class GateTests(unittest.TestCase):
    def test_baseline(self):
        raw = G.read_bytes()
        self.assertEqual(len(raw), 1317)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
            "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a")
        self.assertEqual(invoke("quine"), raw)
        self.assertEqual(invoke("decode", invoke("self").decode().strip()), raw)
        self.assertEqual(invoke("omega").strip(), b"True")

    def test_all_binary_inputs(self):
        for bits in itertools.product((0, 1), repeat=6):
            with self.subTest(bits=bits):
                payload = [0, 0, list(bits), SPEC["transitions"], 6]
                state, head, tape, halted = json.loads(invoke("run", json.dumps(payload)))
                self.assertTrue(halted)
                self.assertEqual(state, SPEC["accept"] if all(bits) else SPEC["reject"])

    def test_short_budget_cannot_accept(self):
        for budget in range(6):
            state, _, _, _ = json.loads(invoke("run", json.dumps(
                [0, 0, [1]*6, SPEC["transitions"], budget])))
            self.assertNotEqual(state, SPEC["accept"])

if __name__ == "__main__":
    unittest.main()
