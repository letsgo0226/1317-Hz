"""Explicit local operator actions, JSON input only."""
import argparse,json,sys,tempfile
from pathlib import Path
from .core import core_bytes,quine,PIN,invoke,encode,decode_text,feedback
from .machine import Lab
from .safety import Candidate,rank
from .wheel import experiments
from .gvm_mathprod import produce,recover
from .upstream.anamnesis import infer, archive, restore
def dump(out):print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
def demo(path):
    with Lab(path) as lab:
        lab.create('U0',{'donor':25,'receiver':0})
        base=lab.snapshot('U0')
        lab.counterfactual('U0',base,'U1')
        tx={'op':'transfer','txid':'T1','payer':'donor','payee':'receiver','amount':5,'source':'sim:fixture'}
        es=[{'op':'tick','delta':1},{'op':'mark','key':'mark','p':3,'k':1},tx]
        lab.fast_forward('U0',es); result=lab.view('U0')
        lab.restore('U0',base);lab.fast_forward('U0',es)
        assert lab.view('U0')['state']==result['state']
        lab.fast_forward('U1',[{'op':'write','key':'branch','value':'counterfactual'}])
        info=lab.compare('U0','U1')
        kb={'schema':1,'facts':[{'atom':'valid','source':'synthetic'}],
            'rules':[{'id':'r','if':['valid'],'then':'review','source':'fixture'}]}
        recalled=archive(kb);assert restore(recalled,recalled['sha256'])==kb
        # Production pilot is a separate synthetic artifact, no account change.
        csv,envelope,prod=produce(Path(__file__).resolve().parents[2]/'1317-Hz.sh',[{'id':'1','title':'宇宙之愛','body':'synthetic'}])
        assert recover(Path(__file__).resolve().parents[2]/'1317-Hz.sh',envelope,prod['input_sha256'])[0]['id']=='1'
        lab.schedule('U0',[{'at':2,'event':{'op':'write','key':'kb_archive','value':json.dumps(recalled)}},
                           {'at':2,'event':{'op':'write','key':'production_evidence','value':json.dumps(prod)}},
                           {'at':3,'event':{'op':'write','key':'feedback','value':json.dumps(feedback(False,True))}}])
        assert restore(json.loads(lab.view('U0')['state']['memory']['kb_archive']),recalled['sha256'])==kb
        return {'scope':'SYNTHETIC_ONLY','G_sha256':PIN,'vm':lab.list(),'comparison':info,
                'reasoning':infer(kb),'production':prod,'cue':feedback(False,True),
                'strategy':rank([Candidate('conversion',None,None,True,True,True)]),
                'settled_revenue':0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--db',default=None)
    a.add_argument('command',choices=['demo','wheel','verify-core','create','view','list','apply','fast-forward','snapshot','restore','rollback','fork','counterfactual','compare','merge','replay','recover','schedule','stop'])
    a.add_argument('args',nargs='*');ns=a.parse_args();cmd,x=ns.command,ns.args
    if cmd=='verify-core':
        src=quine(4);assert src==core_bytes()
        code=invoke(src,'self').strip().decode()
        assert decode_text(code)==src.decode() and invoke(src,'omega').strip()==b'True'
        dump({'G_sha256':PIN,'bytes':len(src),'quine_generations':4});return
    if cmd=='wheel':dump(experiments());return
    if cmd=='demo':
        with tempfile.TemporaryDirectory(prefix='gvm-demo-') as d:dump(demo(Path(d)/'demo.sqlite'))
        return
    if ns.db is None:a.error('explicit --db required for persistent actions')
    with Lab(ns.db) as l:
        if cmd=='create':out=l.create(x[0],json.loads(x[1]))
        elif cmd=='view':out=l.view(x[0])
        elif cmd=='list':out=l.list()
        elif cmd in ('apply','fast-forward'):out=l.apply(x[0],json.loads(x[1]))
        elif cmd=='snapshot':out=l.snapshot(x[0])
        elif cmd in ('restore','rollback'):out=l.restore(*x)
        elif cmd in ('fork','counterfactual'):out=l.fork(*x)
        elif cmd=='compare':out=l.compare(*x)
        elif cmd=='merge':out=l.merge(*x)
        elif cmd=='replay':out=l.replay_from(x[0],x[1],json.loads(x[2]))
        elif cmd=='recover':out=l.recover(*x)
        elif cmd=='schedule':out=l.schedule(x[0],json.loads(x[1]))
        elif cmd=='stop':out=l.stop(*x)
        else:raise ValueError('unknown command')
        dump(out)
if __name__=='__main__':main()
