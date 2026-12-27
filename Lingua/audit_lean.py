"""Require an explicit axiom audit for each declared theorem and no holes/custom axioms."""
import re,sys
from pathlib import Path
s=(Path(__file__).resolve().parent/'G-Lingua-Omega.lean').read_text()
assert not re.search(r'\b(?:sorry|admit|sorryAx)\b',re.sub(r'--[^\n]*','',s)), "proof hole"
assert not re.search(r'^\s*axiom\b',s,re.M), "custom axiom"
names=re.findall(r'^\s*theorem\s+([\w\'.]+)',s,re.M)
prints=re.findall(r'^\s*#print axioms\s+([\w\'.]+)',s,re.M)
assert len(names)==len(prints) and {n.split('.')[-1] for n in names}=={n.split('.')[-1] for n in prints}
log=Path(sys.argv[1]).read_text()
for n in prints:
    assert re.search(r"'[^']*\b"+re.escape(n.split('.')[-1])+r"' (?:depends on axioms:|does not depend on any axioms)",log),n
assert 'sorryAx' not in log and 'error:' not in log
for deps in re.findall(r'depends on axioms: \[([^\]]*)\]',log):
    assert set(deps.split(', '))<= {'propext','Quot.sound','Classical.choice'},deps
print(f"{len(names)} explicit theorem audits passed")
