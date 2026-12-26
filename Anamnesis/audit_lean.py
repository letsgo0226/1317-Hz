"""Audit all individually named Lean theorem dependencies; reject warning/errors or missing theorem audits."""
import pathlib,re,sys
root=pathlib.Path(__file__).resolve().parent
counts={'Anamnesis.lean':17,'Bridge.lean':6,'Codec.lean':2,'ERM.lean':9,'G-TPAM-Omega.lean':15,'Global.lean':23,'NAB.lean':9,'Step.lean':2,'TPAM-v0.1.0.lean':12,'Tape.lean':11}
logs=pathlib.Path(sys.argv[1])
total=0
allowed={'propext','Classical.choice','Quot.sound'}
for f in sorted(list((root/'formal').glob('*.lean'))+list((root/'formal/historical').glob('*.lean'))):
    if f.name not in counts:continue
    source=f.read_text()
    assert not re.search(r'^\s*(axiom|sorry|admit)\b',source,re.M),f
    log=(logs/(f.name+'.log')).read_text()
    assert not re.search(r'error:|warning:|sorryAx',log),f
    declarations=re.findall(r'^\s*#print axioms\s+([^\n]+)',source,re.M)
    rows=[l for l in log.splitlines() if re.match(r"^'.*?' (?:does not depend on any axioms|depends on axioms:)",l)]
    assert len(declarations)==len(rows)==counts[f.name],(f,len(declarations),len(rows))
    found=set()
    for row in rows:
        name=row.split("' ")[0][1:] if "' " in row else ''
        # compare qualified names by suffix, preserving apostrophe theorem names
        matches=[d for d in declarations if name==d or name.endswith('.'+d)]
        assert len(matches)==1 and matches[0] not in found,(f,row,matches)
        found.add(matches[0])
        if 'depends on axioms:' in row:
            axioms=set(re.findall(r'[A-Za-z][A-Za-z0-9_.]*',row.split('depends on axioms:',1)[1]))
            assert axioms<=allowed,(f,axioms)
    assert len(found)==len(declarations)
    total+=len(rows)
    print(f"{f.name}: {len(rows)} theorem audits PASS")
assert total==106,total
print("106 audited theorems (23 new, 83 historical) PASS")
