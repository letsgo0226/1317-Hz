"""Runtime evidence for the immutable source, plus Lean proof-generation and audit."""
import ast
import hashlib
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
G = ROOT / "1317-Hz.sh"
SOURCE = ROOT / "formal/ST06/Ontology.lean"
raw = G.read_bytes()
assert len(raw) == 1317
assert hashlib.sha256(raw).hexdigest() == "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"

# Extract the literal Python body without executing or importing it.
argv = shlex.split(raw.decode("utf-8"))
assert argv[:4] == ["exec", "python3", "-IS", "-c"]
assert argv[-1] == "$@"
parsed = ast.parse(argv[4])
assert len(parsed.body) == 2
assignment = parsed.body[0]
assert isinstance(assignment, ast.Assign)
assert len(assignment.targets) == 1 and isinstance(assignment.targets[0], ast.Name)
assert assignment.targets[0].id == "s"
body = ast.literal_eval(assignment.value)
assert isinstance(body, str)
reconstructed = ("exec python3 -IS -c " + shlex.quote("s="+repr(body)+";exec(s)") + ' "$@"').encode()
assert reconstructed == raw
# Compare Python's actual big-endian conversion with the radix recurrence.
n = 1
for byte in raw:
    n = 256*n+byte
assert n == int.from_bytes(b"\x01"+raw, "big")
out = []
k = n
for _ in raw:
    k, rem = divmod(k, 256)
    out.append(rem)
assert k == 1 and bytes(reversed(out)) == raw

# Run only the inspected, hash-pinned code in a temporary directory.
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "G.sh"
    p.write_bytes(raw)
    env = {"PATH": os.environ["PATH"], "LC_ALL": "C", "HOME": tmp}
    def call(path, *args):
        return subprocess.run(["bash", "--noprofile", "--norc", str(path), *args],
            cwd=tmp, env=env, capture_output=True, check=True, timeout=10).stdout
    assert call(p) == raw
    assert call(p, "quine") == raw
    h = call(p, "self").strip()
    assert int(h, 16) == n
    assert call(p, "decode", h.decode("ascii")) == raw
    assert call(p, "omega").strip() == b"True"
    q = Path(tmp) / "G2.sh"
    q.write_bytes(call(p, "quine"))
    assert call(q, "quine") == raw
    assert call(q, "self") == call(p, "self")
print("ST06_RUNTIME_PASSED: exact canonical bytes, reconstruction, radix codec, quine, self, decode, omega, second generation", flush=True)

# Lean is run in the pinned Mathlib checkout. The actual source bytes instantiate the generic theorems.
s = SOURCE.read_text()
assert not re.search(r"\b(sorry|admit|axiom)\b", s)
names = re.findall(r"^theorem (\w+)", s, re.M)
assert len(names) == 11, names
s += "\nset_option maxRecDepth 8192\nset_option maxHeartbeats 2000000\nnamespace GOntologyST06\n"
s += "def canonicalBytes : List (Fin 256) := " + str(list(raw)) + "\n"
s += """
theorem canonical_length : canonicalBytes.length = 1317 := by decide
theorem canonical_roundtrip :
    (unpack canonicalBytes.reverse.length (pack canonicalBytes.reverse)).reverse =
      canonicalBytes.map Fin.val :=
  big_endian_roundtrip canonicalBytes
#print axioms canonical_length
#print axioms canonical_roundtrip
end GOntologyST06
"""
names += ["canonical_length", "canonical_roundtrip"]
path = Path("ST06Check.lean")
path.write_text(s)
p = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(path)],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(p.stdout, flush=True)
p.check_returncode()
for name in names:
    rows = re.findall(r"'GOntologyST06\." + name +
        r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", p.stdout)
    assert len(rows) == 1 and set(rows[0].replace(",", " ").split()) <= {
        "propext", "Classical.choice", "Quot.sound"
    }, (name, rows)
print("ST06_AUDIT_PASSED", len(names), names)
