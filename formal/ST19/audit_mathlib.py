import pathlib, re, sys
source = pathlib.Path(__file__).with_name("Regularization.lean").read_text()
assert not re.search(r"\b(sorry|admit|axiom|native_decide)\b", source)
log = pathlib.Path(sys.argv[1]).read_text()
lines=[x for x in log.splitlines() if x.startswith("'ST19Mathlib.")]
assert len(lines)==4
for line in lines:
    assert "sorryAx" not in line
    m=re.search(r"axioms: \[(.*)\]",line)
    if m:
        assert set(m[1].split(", ")) <= {"propext","Classical.choice","Quot.sound"},line
    else:
        assert line.endswith("does not depend on any axioms"),line
print("Mathlib 4/4 audit passed")
