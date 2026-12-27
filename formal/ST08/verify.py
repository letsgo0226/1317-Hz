"""Run the hash-pinned G on synthetic tapes and audit ST08 with Lean Std."""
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
    def execute(src, tape, head, rules, steps):
        data = json.dumps([0,head,tape,rules,steps])
        return json.loads(command(src, "run", data))
    move = [[0,0,1,0,-1],[0,100,2,0,-1],[1,0,3,0,0],[2,0,3,100,0]]
    for src in (g,g1,g2):
        for future in (0,100):
            assert execute(src,[0,future],1,move,2) == [3,0,[[0,future],[1,0]],True]
        assert execute(src,[0,0],1,[[0,0,3,100,-1]],1) == [3,0,[[0,0],[1,100]],True]
        for f,expected in [((0,1),[0,1]),((1,0),[]),((1,1),[1]),((0,0),[0])]:
            rules = [[0,b,1,f[b],0] for b in (0,1)]
            fixed = []
            for b in (0,1):
                result = execute(src,[b],0,rules,1)
                assert result == [1,0,[[0,f[b]]],True]
                if result[2][0][1] == b:
                    fixed.append(b)
            assert fixed == expected
print("ST08_RUNTIME_PASSED 33 synthetic runs across three identical generations",flush=True)
s = (ROOT / "formal/ST08/Ledger.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 11 and set(names) == set(re.findall(r"^#print axioms GOntologyST08\.(\w+)", s, re.M))
p = ROOT / "formal/ST08/Ledger.lean"

r = subprocess.run(["lean", "-DwarningAsError=true", str(p)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout, flush=True)
r.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST08\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", r.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST08_AUDIT_PASSED", len(names), names, flush=True)
