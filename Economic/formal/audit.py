#!/usr/bin/env python3
"""Match all named theorems with actual Lean axiom report."""
from pathlib import Path
import re,sys,json
out=Path(sys.argv[1]); root=Path(__file__).resolve().parent
result={}
for module in ('G-Lingua-Omega','G-Payment-Omega','G-Production-Omega','G-Fiscal-Omega','G-Economic-Omega'):
  src=(root/(module+'.lean')).read_text()
  source_no_comments=re.sub(r'/\-.*?\-/', '',src,flags=re.S)
  source_no_comments=re.sub(r'--[^\n]*','',source_no_comments)
  assert not re.search(r'\b(?:sorry|admit|axiom|sorryAx)\b',source_no_comments.replace('#print axioms','')), module
  theorem=re.findall(r'^theorem\s+([A-Za-z_][A-Za-z0-9_]*)',src,re.M)
  printed=re.findall(r'^#print axioms\s+([A-Za-z_][A-Za-z0-9_]*)',src,re.M)
  assert sorted(theorem)==sorted(printed)
  log=(out/(module+'.log')).read_text()
  assert 'error:' not in log and 'sorryAx' not in log
  for n in theorem: 
    m=re.search(r"'[^']+\."+n+r"' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
    assert m,(module,n)
    if m.group(1):
      assert set(m.group(1).split(', ')) <= {'propext','Classical.choice','Quot.sound'}, (module,n,m.group(1))
  result[module]={'theorems':len(theorem),'axiom_reports':len(printed),
    'examples':len(re.findall(r'^example\s*:',src,re.M))}
assert (out/'crosscheck.log').read_text().strip()=='', 'unexpected crosscheck diagnostic'
print(json.dumps(result,indent=2))
