"""Discrete-event virtual machine; persistent SQLite, simulated storage and money."""
import hashlib, json, re, sqlite3
from .core import PIN, canonical, core_bytes, mark, quine, sha
from .safety import gate, POLICY
from .ledger import Ledger

MAX_MACHINES=8
MAX_SNAPSHOTS=64
MAX_STEPS=128
MAX_STATE=65536
MAX_EVENTS=64
MAX_AUDIT=2048
MAX_FILES=16
NAME=re.compile(r'[A-Za-z][A-Za-z0-9_.-]{0,31}\Z')
def check_id(x):
    if type(x)!=str or not NAME.fullmatch(x): raise ValueError('invalid identifier')
    return x
def copy(v): return json.loads(canonical(v))
def bounded(s):
    b=canonical(s)
    if len(b)>MAX_STATE or len(s['history'])>MAX_EVENTS: raise ValueError('state limit')
    return b
def validate(s):
    if type(s)!=dict or set(s)!={'schema','core','family','time','memory','files','ledger','history'}:
        raise ValueError('state schema')
    if type(s['schema'])!=int or s['schema']!=1 or s['core']!=PIN or type(s['time'])!=int or not 0<=s['time']<=10**6:
        raise ValueError('state identity')
    check_id(s['family'])
    for field in ('memory','files'):
        if type(s[field])!=dict or len(s[field])>MAX_FILES: raise ValueError('virtual storage cap')
        for k,v in s[field].items():
            check_id(k)
            if type(v)!=str or len(v.encode())>4096: raise ValueError('virtual item limit')
    if type(s['history'])!=list or len(s['history'])>MAX_EVENTS:
        raise ValueError('history bound')
    Ledger.from_dict(s['ledger'])
    bounded(s); return s
def event(s,e):
    """Pure logical state transition except bounded immutable G mark invocation."""
    s=copy(validate(s))
    if len(canonical(e))>8192:raise ValueError('event byte cap')
    e=copy(e)
    if type(e)!=dict or type(e.get('op'))!=str: raise ValueError('event schema')
    op=e['op']
    if op=='tick' and set(e)=={'op','delta'}:
        d=e['delta']
        if type(d)!=int or not 1<=d<=1000: raise ValueError('tick cap')
        s['time']+=d
    elif op in ('write','file') and set(e)=={'op','key','value'}:
        dest='memory' if op=='write' else 'files'; k=check_id(e['key'])
        if type(e['value'])!=str: raise ValueError('value must be text')
        s[dest][k]=e['value']
    elif op=='mark' and set(e)=={'op','key','p','k'}:
        s['memory'][check_id(e['key'])]=str(mark(e['p'],e['k']))
    elif op=='transfer' and set(e) in ({'op','txid','payer','payee','amount','source'},{'op','txid','payer','payee','amount','source','kind','parent'}):
        l=Ledger.from_dict(s['ledger'])
        l.transfer(e['txid'],e['payer'],e['payee'],e['amount'],e['source'],e.get('kind','TRANSFER'),e.get('parent'))
        s['ledger']=l.to_dict()
    else: raise ValueError('unknown/forbidden event')
    s['history'].append(e)
    return validate(s)
def replay(s, events):
    if type(events)!=list or len(events)>MAX_EVENTS: raise ValueError('replay cap')
    s=copy(s)
    for e in events:s=event(s,e)
    return s

class Lab:
    def __init__(self,path):
        core_bytes()
        self.db=sqlite3.connect(str(path),timeout=3,isolation_level=None)
        self.db.executescript("""
        PRAGMA journal_mode=DELETE;
        PRAGMA synchronous=FULL;
        PRAGMA foreign_keys=ON;
        PRAGMA max_page_count=8192;
        CREATE TABLE IF NOT EXISTS vm(id TEXT PRIMARY KEY,state BLOB NOT NULL,state_hash TEXT NOT NULL,budget INTEGER NOT NULL,stopped INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS snapshot(owner TEXT NOT NULL,sid TEXT NOT NULL,state BLOB NOT NULL,PRIMARY KEY(owner,sid),FOREIGN KEY(owner) REFERENCES vm(id));
        CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY,vm TEXT NOT NULL,op TEXT NOT NULL,before TEXT,after TEXT);
        """)
    def close(self): self.db.close()
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def _tx(self,fn):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            r=fn()
            self.db.execute('COMMIT')
            return r
        except BaseException:
            self.db.execute('ROLLBACK');raise
    def _get(self,i):
        core_bytes()
        check_id(i)
        r=self.db.execute('SELECT state,state_hash,budget,stopped FROM vm WHERE id=?',(i,)).fetchone()
        if r is None: raise KeyError(i)
        state,state_hash,budget,stopped=r
        if len(state)>MAX_STATE or sha(state)!=state_hash or type(budget)!=int or not 0<=budget<=MAX_STEPS or stopped not in (0,1):
            raise ValueError('persistent state cap')
        s=validate(json.loads(state))
        if canonical(s)!=state:raise ValueError('noncanonical state')
        return s,budget,bool(stopped)
    def _log(self,i,op,before,after):
        limit=MAX_AUDIT if op=='STOP' else MAX_AUDIT-MAX_MACHINES
        if self.db.execute('SELECT COUNT(*) FROM audit').fetchone()[0]>=limit:
            raise ValueError('audit capacity: stop and export')
        self.db.execute('INSERT INTO audit(vm,op,before,after) VALUES(?,?,?,?)',(i,op,before,after))
    def _insert(self,i,s,budget):
        if self.db.execute('SELECT COUNT(*) FROM vm').fetchone()[0]>=MAX_MACHINES:raise ValueError('VM cap')
        raw=bounded(validate(s))
        self.db.execute('INSERT INTO vm VALUES(?,?,?,?,0)',(check_id(i),raw,sha(raw),budget))
    def create(self,i,opening,authorized=True):
        def go():
            gate(authorized,False,MAX_STEPS)
            quine(1)
            s={'schema':1,'core':PIN,'family':check_id(i),'time':0,'memory':{},'files':{},
               'ledger':Ledger(opening).to_dict(),'history':[]}
            self._insert(i,s,MAX_STEPS);self._log(i,'CREATE',None,sha(canonical(s)))
            return self.view(i)
        return self._tx(go)
    def view(self,i):
        s,b,stop=self._get(i)
        return {'id':i,'state':copy(s),'remaining':b,'stopped':stop,'policy':dict(POLICY),
                'asset_scope':'ALTERNATIVE_SIMULATION_NOT_AGGREGATE','settled_revenue':0}
    def list(self):
        return [self.view(r[0]) for r in self.db.execute('SELECT id FROM vm ORDER BY id').fetchall()]
    def _charge(self,i,b,steps=1):
        if type(steps)!=int or not 1<=steps<=b:raise PermissionError('budget exceeded')
        self.db.execute('UPDATE vm SET budget=? WHERE id=?',(b-steps,i))
    def apply(self,i,events,authorized=True):
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            if type(events)!=list or not 1<=len(events)<=b or len(events)>MAX_EVENTS:raise ValueError('event count')
            v=replay(s,events)
            self._charge(i,b,len(events))
            self.db.execute('UPDATE vm SET state=?,state_hash=? WHERE id=?',(bounded(v),sha(canonical(v)),i))
            self._log(i,'APPLY',sha(canonical(s)),sha(canonical(v)))
            return self.view(i)
        return self._tx(go)
    def snapshot(self,i,authorized=True):
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            raw=bounded(s); sid=sha(raw)
            if self.db.execute('SELECT 1 FROM snapshot WHERE owner=? AND sid=?',(i,sid)).fetchone() is None:
                if self.db.execute('SELECT COUNT(*) FROM snapshot').fetchone()[0]>=MAX_SNAPSHOTS:raise ValueError('snapshot cap')
                self.db.execute('INSERT INTO snapshot VALUES(?,?,?)',(i,sid,raw))
            self._charge(i,b)
            self._log(i,'SNAPSHOT',sid,sid);return sid
        return self._tx(go)
    def _snapshot(self,i,sid):
        if type(sid)!=str or not re.fullmatch('[0-9a-f]{64}',sid):raise ValueError('snapshot digest')
        r=self.db.execute('SELECT state FROM snapshot WHERE owner=? AND sid=?',(i,sid)).fetchone()
        if not r:raise KeyError('snapshot not owned')
        raw=r[0]
        if len(raw)>MAX_STATE or sha(raw)!=sid:raise ValueError('snapshot integrity')
        s=validate(json.loads(raw))
        if canonical(s)!=raw:raise ValueError('snapshot noncanonical')
        return s
    def restore(self,i,sid,authorized=True):
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            v=self._snapshot(i,sid)
            if v['family']!=s['family']:raise ValueError('unrelated state')
            self._charge(i,b);self.db.execute('UPDATE vm SET state=?,state_hash=? WHERE id=?',(bounded(v),sha(canonical(v)),i))
            self._log(i,'RESTORE',sha(canonical(s)),sid)
            return self.view(i)
        return self._tx(go)
    def fork(self,i,sid,new,authorized=True):
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            v=self._snapshot(i,sid)
            if v['family']!=s['family']:raise ValueError('family mismatch')
            # Split remaining budget. Fork cannot mint compute capacity.
            parent=(b-1)//2; child=b-1-parent
            if child<1:raise PermissionError('insufficient fork budget')
            quine(1)
            self._insert(new,v,child)
            self.db.execute('UPDATE vm SET budget=? WHERE id=?',(parent,i))
            self._log(new,'FORK',sid,sid)
            return self.view(new)
        return self._tx(go)
    def compare(self,left,right):
        a=self.view(left)['state'];b=self.view(right)['state']
        return {'left':left,'right':right,'same_family':a['family']==b['family'],
                'same_core':a['core']==b['core'],'same_state':a==b,
                'different_fields':[k for k in a if a[k]!=b[k]],
                'aggregate_value':None,'scope':'COUNTERFACTUAL'}
    def merge(self,left,right,authorized=True):
        def go():
            a,b,stop=self._get(left);gate(authorized,stop,b)
            z,_,zstop=self._get(right)
            if zstop or a!=z:raise ValueError('divergent or stopped states: conservative merge refused')
            # Merge equal states is identity, never a sum; separate alternatives retained.
            self._charge(left,b)
            self._log(left,'MERGE_EQUAL',sha(canonical(a)),sha(canonical(a)))
            return self.view(left)
        return self._tx(go)
    def replay_from(self,i,sid,events,authorized=True,commit=False):
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            if type(events)!=list or len(events)>MAX_EVENTS or max(1,len(events))>b:raise ValueError('replay cap')
            v=replay(self._snapshot(i,sid),events);self._charge(i,b,max(1,len(events)))
            if commit:self.db.execute('UPDATE vm SET state=?,state_hash=? WHERE id=?',(bounded(v),sha(canonical(v)),i))
            self._log(i,'REPLAY_COMMIT' if commit else 'REPLAY_COMPARE',sha(canonical(s)),sha(canonical(v)))
            return {'state':v,'same_as_now':v==s,'committed':commit,'settled_revenue':0}
        return self._tx(go)
    def stop(self,i,authorized=True):
        def go():
            check_id(i)
            if type(authorized)!=bool or not authorized:raise PermissionError('not authorized')
            r=self.db.execute('SELECT state_hash,stopped FROM vm WHERE id=?',(i,)).fetchone()
            if not r:raise KeyError(i)
            old,stopped=r
            if stopped!=1:
                self.db.execute('UPDATE vm SET stopped=1 WHERE id=?',(i,))
                self._log(i,'STOP',old,old)
            try:return self.view(i)
            except (ValueError,TypeError,KeyError):return {'id':i,'stopped':True,'state':'UNKNOWN_CORRUPTED'}
        return self._tx(go)
    def recover(self,i,sid,authorized=True):
        """Explicit trusted local snapshot recovery, never alters control history."""
        def go():
            check_id(i)
            r=self.db.execute('SELECT state_hash,budget,stopped FROM vm WHERE id=?',(i,)).fetchone()
            if not r:raise KeyError(i)
            old,b,stop=r
            if type(b)!=int or not 0<=b<=MAX_STEPS or stop not in (0,1):raise ValueError('control corrupt')
            gate(authorized,bool(stop),b)
            v=self._snapshot(i,sid)
            self._charge(i,b)
            self.db.execute('UPDATE vm SET state=?,state_hash=? WHERE id=?',(bounded(v),sid,i))
            self._log(i,'RECOVER_PINNED',old,sid)
            return self.view(i)
        return self._tx(go)
    def fast_forward(self,i,events,authorized=True):
        return self.apply(i,events,authorized)
    def counterfactual(self,i,sid,new,authorized=True):
        return self.fork(i,sid,new,authorized)

    def schedule(self,i,tasks,authorized=True):
        """One finite, deterministic virtual-time batch; no wall-clock daemon."""
        def go():
            s,b,stop=self._get(i);gate(authorized,stop,b)
            if type(tasks)!=list or not 1<=len(tasks)<=16:raise ValueError('schedule cap')
            indexed=[]
            for seq,t in enumerate(tasks):
                if type(t)!=dict or set(t)!={'at','event'} or type(t['at'])!=int or not s['time']<=t['at']<=s['time']+1000:
                    raise ValueError('scheduled virtual time outside horizon')
                if type(t['event'])!=dict or t['event'].get('op')=='tick':raise ValueError('scheduled op')
                indexed.append((t['at'],seq,t['event']))
            events=[];now=s['time']
            for at,seq,e in sorted(indexed,key=lambda t:(t[0],t[1])):
                if at>now:events.append({'op':'tick','delta':at-now});now=at
                events.append(e)
            if len(events)>b:raise PermissionError('budget exceeded')
            v=replay(s,events);self._charge(i,b,len(events))
            self.db.execute('UPDATE vm SET state=?,state_hash=? WHERE id=?',(bounded(v),sha(canonical(v)),i))
            self._log(i,'FINITE_SCHEDULE',sha(canonical(s)),sha(canonical(v)))
            return self.view(i)
        return self._tx(go)
