"""Audit ST07 and independently rerun the unmodified ST06 verification."""
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
g = (ROOT / "1317-Hz.sh").read_bytes()
assert len(g) == 1317
assert hashlib.sha256(g).hexdigest() == "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
subprocess.run(["python3", str(ROOT / "formal/ST06/verify.py")], check=True)
s = (ROOT / "formal/ST07/Counterexample.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 17 and set(names) == set(re.findall(r"^#print axioms (\w+)", s, re.M))
p = Path("ST07Check.lean")
p.write_text(s)
r = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(p)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout, flush=True)
r.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST07\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", r.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST07_AUDIT_PASSED", len(names), names, flush=True)
