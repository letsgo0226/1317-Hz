"""Run the hash-pinned G on synthetic tapes and audit ST09 with Lean Std."""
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
    import itertools
    demand = (1,0,1,0,0,1,0,0)
    accepted = []
    for bits in itertools.product((0,1), repeat=8):
        result = execute(g, [2+b for b in bits], 0,
                         [[0,2,0,0,1],[0,3,0,1,1]], 8)
        assert result == [0,8,[[j,b] for j,b in enumerate(bits)],True]
        actions = [v for j,v in result[2]]
        if all(a >= d for a,d in zip(actions,demand)):
            accepted.append(100*sum(actions)+40)
    assert len(accepted)==32 and min(accepted)==340 and max(accepted)==840
    base = 800
    cost = min(accepted)  # synthetic tariff 1 unit/Wh
    assert base-cost == 460
    def loop(income, reserve, expense, cap):
        target = 0
        for month in range(12):
            before = target+reserve
            available = reserve+income-expense
            if available < 0:
                break
            transfer = min(cap,available)
            reserve = available-transfer
            target += transfer
            assert target+reserve+expense == before+income
        return target,reserve
    assert loop(0,0,0,460)==(0,0)
    assert loop(0,1380,0,460)==(1380,0)
    assert loop(800,0,base,460)==(0,0)
    assert loop(800,0,cost,460)==(5520,0)
    assert loop(340,0,cost,460)==(0,0)
print("ST09_RUNTIME_PASSED 256 tapes, 32 service-preserving, 5 ledger scenarios",flush=True)
s = (ROOT / "formal/ST09/Ledger.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 7 and set(names) == set(re.findall(r"^#print axioms GOntologyST09\.(\w+)", s, re.M))
p = ROOT / "formal/ST09/Ledger.lean"

r = subprocess.run(["lean", "-DwarningAsError=true", str(p)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout, flush=True)
r.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST09\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", r.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST09_AUDIT_PASSED", len(names), names, flush=True)
