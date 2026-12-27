"""Bridge to pinned prior public implementations. No financial operations."""
from upstream import economic, anamnesis
from ledger import Ledger, ev
from reasoning import Rule,infer
from hashlib import sha256
from pathlib import Path
import json
def check_core():
    # Reuse the upstream verifier; avoids duplicating G executable semantics.
    b=anamnesis.check_g()
    return dict(core_bytes=len(b),core_sha256=sha256(b).hexdigest(),quine_exact=anamnesis.g('quine')==b)
def bridge_prior():
    p=economic.payment_example()
    assert p['reconcile']['match'] and p['real_operations'] is False
    buckets=p['status']['buckets']; rows={}
    for c,b in buckets.items():
        assert b['gross']==sum(b[x] for x in economic.BUCKETS if x!='gross')
        rows[c]=dict(mode='SYNTHETIC_ONLY',gross_capture=b['gross'],
                     pending=b['pending'],available_provider_balance=b['available'],
                     reserve=b['reserved'],in_transit=b['transit'],
                     modeled_bank_receipts=b['settled'],fees=b['fees'],refunds=b['refunds'],loss=b['loss'],
                     gross_less_fees_refunds_losses=b['gross']-b['fees']-b['refunds']-b['loss'],
                     # Bank withdrawal is an internal transfer and never incremental profit.
                     incremental_profit_from_withdrawal=0,actual_settlement_proven=False)
    return rows
def reconstruct():
    l=Ledger()
    for e in [ev(1,'PENDING_PAYMENT','one',100),ev(2,'SETTLED_REVENUE','one',100)]:
        l.apply(e,authorized=True)
    raw=l.export()
    # Existing exact codec, bounded by upstream 65536-byte constraint for this adapter.
    code=anamnesis.enc(raw)
    restored=anamnesis.dec(code)
    assert restored==raw
    l2=Ledger.recover(restored,expected_manifest_sha256=sha256(raw).hexdigest())
    assert l2.snapshot()==l.snapshot()
    return {'scope':'finite exact synthetic archive', 'roundtrip':True,'amount':l2.net_profit,
            'archive_sha256':sha256(raw).hexdigest()}
def reasoning_compare():
    k={'schema':1,'facts':[{'atom':'LegalResources','source':'synthetic'},{'atom':'Demand','source':'synthetic'}],
       'rules':[{'id':'r1','if':['LegalResources','Demand'],'then':'PotentialValue','source':'synthetic'}]}
    prior=anamnesis.infer(k)
    ours=infer({x['atom']:{'source':x['source'],'status':'ASSUMED_PREMISE'} for x in k['facts']},
               [Rule(tuple(r['if']),r['then'],r['id']) for r in k['rules']], 'PotentialValue')
    assert ('PotentialValue' in prior['derived'])==(ours['VERIFICATION STATUS']=='DEDUCED_CONDITIONALLY')
    missing=infer({},[],'PositiveRevenue')
    assert missing['EVIDENCE']['countermodel'] is not None
    return {'prior':prior,'current':ours,'positive_revenue_not_entailed':missing}
if __name__=='__main__':
    print(json.dumps({'core':check_core(),'payment_bridge':bridge_prior(),'reconstruction':reconstruct(),'reasoning':reasoning_compare()},indent=2))
