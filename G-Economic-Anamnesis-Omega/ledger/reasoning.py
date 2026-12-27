"""Finite propositional Horn inference and independently enumerated semantic check.
No premise is automatically an observed real-world fact."""
from itertools import product
from dataclasses import dataclass
STATUS={'ASSUMED_PREMISE','OBSERVED_FACT','DEDUCED_CONDITIONALLY','FORMALLY_VERIFIED','UNKNOWN','CONTRADICTED'}

@dataclass(frozen=True)
class Rule:
    body:tuple[str,...]
    head:str
    name:str

def infer(premises:dict[str,dict],rules:list[Rule],query:str):
    atoms=set(premises)|{query}
    for r in rules: atoms.update(r.body); atoms.add(r.head)
    if len(atoms)>16 or len(rules)>128: raise ValueError('finite budget')
    for p,meta in premises.items():
        if meta.get('status') not in ('ASSUMED_PREMISE','OBSERVED_FACT') or not meta.get('source'):
            raise ValueError('invalid evidence')
    known=set(premises); deriv=[]
    for _ in range(len(atoms)+1):
        before=len(known)
        for r in rules:
            if r.head not in known and set(r.body)<=known:
                known.add(r.head); deriv.append({'rule':r.name,'premise':list(r.body),'conclusion':r.head})
        if len(known)==before:break
    # Independent exhaustive check of premises and implications.
    names=sorted(atoms); counter=None; models=0
    for bits in product((False,True),repeat=len(names)):
        m=dict(zip(names,bits))
        if all(m[p] for p in premises) and all(not all(m[b] for b in r.body) or m[r.head] for r in rules):
            models+=1
            if not m[query] and counter is None: counter=m
    assert (query in known)==(counter is None)
    return {'SOURCE':'explicit finite synthetic premises','PREMISE':premises,
            'RULE':[dict(name=r.name,body=list(r.body),head=r.head) for r in rules],
            'DERIVATION':deriv,'CONCLUSION':query,'EVIDENCE':{'models':models,'countermodel':counter},
            'VERIFICATION STATUS':'DEDUCED_CONDITIONALLY' if query in known else 'UNKNOWN',
            'scope':'finite positive propositional Horn; exhaustive semantic oracle not general modal/tableau prover'}
