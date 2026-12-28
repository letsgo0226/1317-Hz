"""Perform only offline tests and explicitly audited Lean compilation."""
import os
import pathlib
import subprocess
import sys
import re
here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
for file in ("counterexample.py","countermodels.py","entropy_observation.py","modal_causal.py"):
    subprocess.run([sys.executable, "-B", str(here / file)], check=True, cwd=root)
lean = os.environ.get("LEAN", "lean")
proofs = 0
for file, expected in (("Identity.lean",17),("ST19Ledger.lean",8),("Boundaries.lean",8)):
    p = here / file
    source = p.read_text()
    assert not re.search(r"\b(sorry|admit|axiom|native_decide)\b", re.sub(r"(?s)/-.*?-/", "", re.sub(r"--[^\n]*","",source)))
    r = subprocess.run([lean,"-DwarningAsError=true",str(p)],capture_output=True,text=True,check=True,cwd=root)
    print(r.stdout,end="")
    assert not r.stderr, r.stderr
    lines = [line for line in r.stdout.splitlines() if line.startswith("'ST19")]
    assert len(lines)==expected, lines
    for line in lines:
        assert "sorryAx" not in line
        m = re.search(r"axioms: \[(.*)\]",line)
        if m:
            assert set(m[1].split(", ")) <= {"propext","Classical.choice","Quot.sound"},line
        else:
            assert line.endswith("does not depend on any axioms"),line
    proofs+=len(lines)
assert proofs==33
print("ST19_STD_AUDIT_PASSED: 33 named proofs (25 requested + 8 strengthening)")
