"""Finite signed-label timeline and local multi-process scheduling. SYNTHETIC ONLY."""
from __future__ import annotations
from pathlib import Path
import sys, json, hashlib, multiprocessing
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'prior/G-Virtual-Machine-Omega'))
from gvm.ledger import Ledger,Rejected,canon,copy,digest
from gvm.core import PIN, core_bytes, mark, quine, invoke
MAX_LABEL=10**6;MAX_STATES=32;MAX_BRANCHES=8;MAX_JOBS=16;MAX_BUDGET=128
def require(ok,msg):
    if not ok:raise Rejected(msg)
def label(n):
    require(type(n) is int and -MAX_LABEL<=n<=MAX_LABEL,'signed label cap')
    return n
def worker(job):
    # Constant allowlist; arguments are data, never executable strings.
    op=job['op']
    if op=='mark':
        result=mark(job['p'],job['k'])
    elif op=='quine':
        result=hashlib.sha256(quine(job['n'])).hexdigest()
        require(result==PIN,'quine mismatch')
    elif op=='omega':
        result=invoke(core_bytes(),'omega').strip().decode('ascii')
        require(result=='True','omega mismatch')
    else: raise Rejected('job excluded')
    import os
    return {'id':job['id'],'result':result,'pid':os.getpid(),'core_sha256':PIN}

def validate_job(j):
    require(type(j) is dict and type(j.get('id')) is str and 0<len(j['id'])<=64,'job schema')
    require(all(c.isascii() and (c.isalnum() or c in '-_.') for c in j['id']),'job ID')
    op=j.get('op')
    if op=='mark':
        require(set(j)=={'id','op','p','k'} and type(j['p']) is int and 2<=j['p']<=10000 and type(j['k']) is int and 0<=j['k']<=2,'mark args')
        return 1
    if op=='quine':
        require(set(j)=={'id','op','n'} and type(j['n']) is int and 1<=j['n']<=8,'quine args')
        return j['n']
    if op=='omega':
        require(set(j)=={'id','op'},'omega args');return 1
    raise Rejected('unknown operation')

class Timeline:
    """In-process supervisor; history labels are integers, not physical time.
    A single monotone resource counter covers branches, snapshots and compute attempts.
    Alternative ledgers are not additive holdings; merge only identical full states.
    """
    def __init__(self,opening,budget=64):
        core_bytes()
        require(type(budget) is int and 0<=budget<=MAX_BUDGET,'budget cap')
        self.initial=budget;self.spent=0;self.remaining=budget;self.stopped=False
        s=dict(core=PIN,time=0,ledger=Ledger(opening).to_dict(),memory={})
        self._branches={'root':s};self._snapshots={};self._jobs={};self._results={};self._tx_registry={};self._source_registry={}
    def _check(self,authorized):
        if authorized is not True or self.stopped:raise PermissionError('revoked or stopped')
    def _charge(self,n,authorized):
        self._check(authorized)
        require(type(n) is int and 0<n<=self.remaining,'resource cap')
        self.remaining-=n;self.spent+=n
        assert self.remaining+self.spent==self.initial
    def _branch(self,b):
        require(type(b) is str and b in self._branches,'branch')
        return copy(self._branches[b])
    def view(self,b='root'):
        return dict(state=self._branch(b),remaining=self.remaining,spent=self.spent,initial=self.initial,
                    stopped=self.stopped,scope='ALTERNATIVE_SYNTHETIC_NO_PHYSICAL_TIME_OR_SETTLEMENT')
    def move(self,b,delta,*,authorized):
        self._check(authorized);s=self._branch(b)
        require(type(delta) is int and -1000<=delta<=1000 and delta!=0,'delta cap')
        s['time']=label(s['time']+delta)
        self._charge(1,authorized);self._branches[b]=s
        return self.view(b)
    def snapshot(self,b,*,authorized):
        self._check(authorized);s=self._branch(b);key=digest(s)
        require(key in self._snapshots or len(self._snapshots)<MAX_STATES,'snapshot cap')
        self._charge(1,authorized);self._snapshots.setdefault(key,s)
        return key
    def _read_snap(self,sid):
        require(type(sid) is str and sid in self._snapshots,'unknown snapshot')
        s=copy(self._snapshots[sid]);require(digest(s)==sid,'snapshot integrity')
        Ledger.from_dict(s['ledger']);label(s['time'])
        return s
    def restore(self,b,sid,*,authorized):
        self._check(authorized);self._branch(b);s=self._read_snap(sid)
        self._charge(1,authorized);self._branches[b]=s
        return self.view(b)
    def fork(self,b,sid,new,*,authorized):
        self._check(authorized);self._branch(b);s=self._read_snap(sid)
        require(type(new) is str and 0<len(new)<=32 and new not in self._branches and len(self._branches)<MAX_BRANCHES,'branch cap')
        self._charge(1,authorized);self._branches[new]=s
        return self.view(new)
    def merge(self,left,right,*,authorized):
        self._check(authorized);a=self._branch(left);b=self._branch(right)
        require(a==b,'divergent alternative states; reject rather than sum')
        self._charge(1,authorized)
        return self.view(left)
    def transfer(self,b,*,authorized,**event):
        self._check(authorized);s=self._branch(b)
        # Preserve lineage of identifiers across restore/fork; replays may represent
        # the same hypothetical event, but cannot add it twice to any ledger.
        normalized=dict(event);normalized.setdefault('kind','TRANSFER');normalized.setdefault('parent',None)
        txid=normalized.get('txid');source=normalized.get('source')
        l=Ledger.from_dict(s['ledger']);result=l.transfer(**normalized)
        require(txid not in self._tx_registry or self._tx_registry[txid]==normalized,'cross-branch transaction conflict')
        require(source not in self._source_registry or self._source_registry[source]==txid,'cross-branch funding reference conflict')
        self._charge(1,authorized)
        self._tx_registry[txid]=copy(normalized);self._source_registry[source]=txid
        s['ledger']=l.to_dict();self._branches[b]=s
        return result
    def schedule(self,jobs,*,authorized,workers=2):
        self._check(authorized)
        require(type(jobs) is list and 1<=len(jobs)<=MAX_JOBS,'job cap')
        require(type(workers) is int and 1<=workers<=4,'worker cap')
        ids=set();pending=[];cost=0
        for j in jobs:
            c=validate_job(j);i=j['id']
            require(i not in ids,'duplicate batch ID');ids.add(i)
            if i in self._jobs:
                require(self._jobs[i]==j,'conflicting job ID')
                require(i in self._results,'prior attempt failed; no automatic retry')
            else:pending.append(copy(j));cost+=c
        if pending:
            # Reserve all work before scheduling. Failed work is charged; never regenerate budget.
            self._charge(cost,authorized)
            self._jobs.update({j['id']:j for j in pending})
            with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn')) as pool:
                futures=[pool.submit(worker,j) for j in pending]
                for f in futures:
                    r=f.result(timeout=20);self._results[r['id']]=r
        return [copy(self._results[j['id']]) for j in jobs]
    def stop(self,*,authorized):
        if authorized is not True:raise PermissionError('not authorized')
        self.stopped=True
