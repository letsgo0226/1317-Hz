"""Run the hash-pinned G on synthetic tapes and audit ST10 with Lean Std."""
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
g = (ROOT / "1317-Hz.sh").read_bytes()
assert len(g) == 1317
assert hashlib.sha256(g).hexdigest() == "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
import json
import tempfile

if not __debug__:
    raise RuntimeError("Assertions must remain enabled")
with tempfile.TemporaryDirectory() as tmp:
    def command(src, *args):
        return subprocess.check_output(["bash", "--noprofile", "--norc", "-c",
            src.decode("ascii"), "G", *args], cwd=tmp, timeout=10)
    g1 = command(g, "quine")
    g2 = command(g1, "quine")
    assert g == g1 == g2
    code = command(g, "self").decode().strip()
    assert command(g, "decode", code) == g
    from fractions import Fraction as Q
    for z in [Q(-2), Q(-1,2), Q(0), Q(1,2), Q(99,100), Q(2)]:
        for b,r in [(int(code,16),0),(100,3),(100,-3),(0,0)]:
            f = b/(1-z)+r*z/(1-z)**2
            assert (1-z)**2*f == b*(1-z)+r*z
            if r==0:
                assert (1-z)*f == b
print("ST10_RUNTIME_PASSED two quine generations, codec round trip, 24 exact rational checks",flush=True)
s = (ROOT / "formal/ST10/Continuation.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 9 and set(names) == set(re.findall(r"^#print axioms GOntologyST10\.(\w+)", s, re.M))
p = ROOT / "formal/ST10/Continuation.lean"

r = subprocess.run(["lake","env","lean", "-DwarningAsError=true", str(p)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout, flush=True)
r.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST10\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", r.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST10_AUDIT_PASSED", len(names), names, flush=True)
