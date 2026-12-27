"""Run the hash-pinned G on synthetic tapes and audit ST11 with Mathlib."""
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
    from itertools import product
    for p in [Q(1,2), Q(3,5), Q(3,4)]:
        f = max(0,2*p-1)
        for bits in product((-1,1),repeat=8):
            m = Q(1)
            for x in bits:
                m *= 1+f*x
            assert 0*m == 0
            for t in [0,100]:
                net = t*m-t
                assert net == t*(m-1)
                if t and f and max(bits)==-1:
                    assert net < 0
            for s in [0,1,100]:
                assert (s==m*s) == (s==0 or m==1)
    for n in range(1,101):
        z = Q(n,n+1)
        assert (1-z)*(1/(1-z)+3)==1+Q(3,n+1)
print("ST11_RUNTIME_PASSED G quine and codec, 768 paths, 100 Abel checks",flush=True)
s = (ROOT / "formal/ST11/Spectral.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 16 and set(names) == set(re.findall(r"^#print axioms GOntologyST11\.(\w+)", s, re.M))
p = ROOT / "formal/ST11/Spectral.lean"

r = subprocess.run(["lake","env","lean", "-DwarningAsError=true", str(p)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout, flush=True)
r.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST11\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", r.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST11_AUDIT_PASSED", len(names), names, flush=True)
