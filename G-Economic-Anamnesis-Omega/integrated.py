"""Offline inter-module handoff: artifact != source of settlement."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'ledger'),str(ROOT/'mathprod'),str(ROOT/'upstream/G-Loop')]
from ledger import Ledger,Event,Violation
import production,loop,bridge
from core_identity import PIN,verify
def execute():
    art,proof=production.run(ROOT/'1317-Hz.sh',production.sample_records())
    assert hashlib.sha256(art).hexdigest()==proof['csv_sha256']
    l=Ledger(initial_balance=0)
    t='synthetic-artifact'
    op=Event('proposal-1','POTENTIAL_VALUE',t,500,'synthetic:artifact:'+proof['csv_sha256'])
    assert l.apply(op,authorized=True)=='APPLIED_SYNTHETIC'
    assert l.net_profit==l.balance==0
    assert l.apply(op,authorized=True)=='IDEMPOTENT_REPLAY'
    # A produced artifact does not justify claiming a settlement.
    try:l.apply(Event('fake-credit','SETTLED_REVENUE',t,500,'synthetic:unmatched'),authorized=True);raise AssertionError('unexpected credit')
    except Violation:pass
    assert l.balance==0
    # Fully synthetic scenario, never a real receipt.
    for k,kind in enumerate(['PREDICTED_REVENUE','ACCOUNTS_RECEIVABLE','PENDING_PAYMENT','SETTLED_REVENUE'],2):
      assert l.apply(Event('scenario-'+str(k),kind,t,500,'synthetic:scenario-'+str(k)),authorized=True)=='APPLIED_SYNTHETIC'
    assert l.apply(Event('modeled-cost','COST','cost-1',20,'synthetic:cost'),authorized=True)=='APPLIED_SYNTHETIC'
    assert l.net_profit==480
    raw=l.export()
    l2=Ledger.recover(raw,expected_manifest_sha256=hashlib.sha256(raw).hexdigest())
    assert l2.snapshot()==l.snapshot()
    src=(ROOT/'1317-Hz.sh').read_bytes()
    s=0; transitions=[]
    for delta in (0,-1,0,480):
       nxt,s=loop.feedback(src,s,delta);assert nxt==src;transitions.append({'synthetic_delta':delta,'review_flag':s})
    before=l2.snapshot()
    assert l2.apply(Event('blocked','COST','cost-2',1,'synthetic:denied'),authorized=False)=='REJECTED_UNAUTHORIZED'
    assert l2.snapshot()==before
    l2.apply(Event('stop','STOP','stop-1',0,'synthetic:stop'),authorized=True)
    assert l2.apply(Event('after-stop','COST','cost-3',1,'synthetic:denied2'),authorized=True)=='REJECTED_STOPPED'
    return {'scope':'LEVEL 2 synthetic bounded integration only','core_sha256':PIN,'artifact_sha256':proof['csv_sha256'],'produced':True,'artifact_alone_balance':0,'unmatched_credit_rejected':True,'synthetic_net':480,'actual_financially_settled':'NONE','actual_profit':'UNKNOWN','ledger_recovered':True,'G_Loop_transitions':transitions,'stopped':True,'prior_bridge':bridge.bridge_prior(),'cost_experiment':proof}
if __name__=='__main__':print(json.dumps(execute(),indent=2,ensure_ascii=False))
