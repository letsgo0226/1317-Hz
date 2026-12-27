"""Bounded, offline, synthetic economic accounting model. No network or financial API."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from enum import Enum
import json
import hashlib
from typing import Any

MAX_AMOUNT = 10**12
MAX_EVENTS = 4096
MAX_BYTES = 4_000_000
GENESIS = '0'*64
CURRENCY = 'SIM-CENT'
SCOPE = 'OFFLINE_SYNTHETIC_NOT_REAL_SETTLEMENT'

class Violation(ValueError): pass

def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False).encode('utf-8')

def parse_strict(raw: bytes):
    if type(raw) is not bytes or len(raw)>MAX_BYTES: raise Violation('invalid encoded bytes or size')
    def pairs(seq):
        out={}
        for k,v in seq:
            if k in out: raise Violation('duplicate JSON key')
            out[k]=v
        return out
    obj=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,
                   parse_constant=lambda s: (_ for _ in ()).throw(Violation('nonfinite')))
    if canonical(obj)!=raw: raise Violation('noncanonical encoding')
    return obj

def digest(obj): return hashlib.sha256(canonical(obj)).hexdigest()

def token(s):
    if type(s) is not str or not 1<=len(s)<=128 or not all(c.isascii() and (c.isalnum() or c in '_.:-') for c in s):
        raise Violation('invalid identifier')
    return s

def amount(a, allow_zero=False):
    if type(a) is not int or not (0 if allow_zero else 1)<=a<=MAX_AMOUNT: raise Violation('invalid amount')
    return a

class Kind(str,Enum):
    POTENTIAL_VALUE='POTENTIAL_VALUE'
    PREDICTED_REVENUE='PREDICTED_REVENUE'
    ACCOUNTS_RECEIVABLE='ACCOUNTS_RECEIVABLE'
    PENDING_PAYMENT='PENDING_PAYMENT'
    SETTLED_REVENUE='SETTLED_REVENUE'
    CANCEL='CANCEL'
    REFUND='REFUND'
    COST='COST'
    OWN_TRANSFER_IN='OWN_TRANSFER_IN'
    OWN_TRANSFER_OUT='OWN_TRANSFER_OUT'
    STOP='STOP'
    DISPUTE='DISPUTE'

@dataclass(frozen=True)
class Event:
    event_id:str
    kind:str
    transaction_id:str
    amount:int
    source_ref:str
    def validate(self):
        token(self.event_id); token(self.kind); token(self.transaction_id); token(self.source_ref)
        if self.kind not in {k.value for k in Kind}: raise Violation('unknown event kind')
        if self.kind in ('CANCEL','STOP','DISPUTE'):
            if type(self.amount) is not int or self.amount!=0: raise Violation('expected zero amount')
        else: amount(self.amount)
        if not self.source_ref.startswith('synthetic:'): raise Violation('only synthetic evidence admitted')

def _mutable_snapshot(l):
    return dict(scope=SCOPE,currency=CURRENCY,initial_balance=l.initial_balance,
                available_balance=l.balance,settled_revenue=l.settled,
                refunds=l.refunds,cost=l.cost,net_profit=l.net_profit,transfers_in=l.transfers_in,
                transfers_out=l.transfers_out,transactions=l.transactions,
                cash_source_refs=sorted(l.cash_source_refs), stopped=l.stopped, head=l.head,
                event_count=len(l.entries))

class Ledger:
    def __init__(self, initial_balance=0, max_events=MAX_EVENTS):
        self.initial_balance=amount(initial_balance,True); self.balance=self.initial_balance
        if type(max_events) is not int or not 0<=max_events<=MAX_EVENTS: raise Violation('invalid event bound')
        self.max_events=max_events
        self.settled=self.refunds=self.cost=self.transfers_in=self.transfers_out=0
        self.transactions={}; self.cash_source_refs=set(); self.entries=[]; self.seen={}
        self.stopped=False; self.head=GENESIS
    @property
    def net_profit(self): return self.settled-self.refunds-self.cost
    def snapshot(self):
        # Copy data so caller cannot mutate the actual ledger through result.
        return json.loads(canonical(_mutable_snapshot(self)))
    def _assert_identity(self):
        assert self.balance==self.initial_balance+self.net_profit+self.transfers_in-self.transfers_out
        assert self.balance>=0
    def apply(self,e: Event, *, authorized:bool):
        if type(e) is not Event: raise Violation('expected exact event type')
        e.validate()
        if authorized is not True: return 'REJECTED_UNAUTHORIZED'
        content=asdict(e)
        previous=self.seen.get(e.event_id)
        if previous is not None:
            if previous == content: return 'IDEMPOTENT_REPLAY'
            raise Violation('event identifier collision')
        # STOP can itself be idempotent, but no new event may alter stopped ledger.
        if self.stopped: return 'REJECTED_STOPPED'
        if len(self.entries)>=self.max_events: return 'REJECTED_RESOURCE_CAP'
        k=e.kind; tx=e.transaction_id; a=e.amount
        old=self.transactions.get(tx)
        new=None; delta=0
        cash=k in ('SETTLED_REVENUE','REFUND','COST','OWN_TRANSFER_IN','OWN_TRANSFER_OUT')
        if cash and e.source_ref in self.cash_source_refs: raise Violation('duplicate cash source ref')
        if k in ('POTENTIAL_VALUE','PREDICTED_REVENUE','ACCOUNTS_RECEIVABLE','PENDING_PAYMENT'):
            allowed={'POTENTIAL_VALUE':(None,), 'PREDICTED_REVENUE':(None,'POTENTIAL_VALUE'),
                     'ACCOUNTS_RECEIVABLE':(None,'PREDICTED_REVENUE'),
                     'PENDING_PAYMENT':(None,'ACCOUNTS_RECEIVABLE')}
            if (old['state'] if old else None) not in allowed[k]: raise Violation('invalid classification transition')
            new=dict(state=k,amount=a,refunded=0,disputed=False)
        elif k=='SETTLED_REVENUE':
            if old is None or old['state']!='PENDING_PAYMENT' or old['amount']!=a:
                raise Violation('settlement needs matching synthetic pending payment')
            new=dict(old,state=k); delta=a
        elif k=='REFUND':
            if old is None or old['state']!='SETTLED_REVENUE' or old['refunded']+a>old['amount']:
                raise Violation('refund exceeds settlement or no eligible settlement')
            new=dict(old,refunded=old['refunded']+a); delta=-a
        elif k=='CANCEL':
            if old is None or old['state'] not in ('POTENTIAL_VALUE','PREDICTED_REVENUE','ACCOUNTS_RECEIVABLE','PENDING_PAYMENT'):
                raise Violation('cannot cancel a completed payment or absent transaction')
            new=dict(old,state=k)
        elif k=='DISPUTE':
            if old is None or old['state']!='SETTLED_REVENUE' or old['disputed']:
                raise Violation('invalid dispute')
            new=dict(old,disputed=True)
        elif k in ('COST','OWN_TRANSFER_IN','OWN_TRANSFER_OUT'):
            if old is not None: raise Violation('transaction id already used')
            new=dict(state=k,amount=a,refunded=0,disputed=False)
            delta=a if k=='OWN_TRANSFER_IN' else -a
        elif k=='STOP':
            if old is not None: raise Violation('STOP id already used')
        else: raise Violation('unsupported event')
        if not 0<=self.balance+delta<=MAX_AMOUNT: raise Violation('insufficient modeled balance or overflow')
        # Validate and compute proposed full hash record before any mutation.
        record={'prev':self.head,'event':content}
        record['hash']=digest(record)
        if new is not None: self.transactions[tx]=new
        self.balance+=delta
        if cash: self.cash_source_refs.add(e.source_ref)
        if k=='SETTLED_REVENUE': self.settled+=a
        elif k=='REFUND': self.refunds+=a
        elif k=='COST': self.cost+=a
        elif k=='OWN_TRANSFER_IN': self.transfers_in+=a
        elif k=='OWN_TRANSFER_OUT': self.transfers_out+=a
        elif k=='STOP': self.stopped=True
        self.head=record['hash']; self.entries.append(record); self.seen[e.event_id]=content
        self._assert_identity()
        return 'APPLIED_SYNTHETIC'
    def export(self):
        obj=dict(schema='g.economic.synthetic.1',scope=SCOPE,initial=self.initial_balance,
                 max_events=self.max_events,entries=self.entries,head=self.head)
        out=canonical(obj)
        if len(out)>MAX_BYTES: raise Violation('encoded journal too large')
        return out
    @classmethod
    def recover(cls,raw,*,expected_manifest_sha256):
        # An independently retained archive digest detects corruption/truncation/rewrites.
        # It is not authentication without an external trust anchor.
        if hashlib.sha256(raw).hexdigest()!=expected_manifest_sha256: raise Violation('archive digest mismatch')
        obj=parse_strict(raw)
        if not isinstance(obj,dict) or set(obj)!={'schema','scope','initial','max_events','entries','head'} or obj['schema']!='g.economic.synthetic.1' or obj['scope']!=SCOPE:
            raise Violation('archive format')
        l=cls(obj['initial'],obj['max_events'])
        if type(obj['entries']) is not list or len(obj['entries'])>l.max_events: raise Violation('entry count')
        for rec in obj['entries']:
            if not isinstance(rec,dict) or set(rec)!={'prev','event','hash'} or rec['prev']!=l.head or rec['hash']!=digest({'prev':rec['prev'],'event':rec['event']}):
                raise Violation('chain integrity')
            if l.apply(Event(**rec['event']),authorized=True)!='APPLIED_SYNTHETIC' or l.entries[-1]!=rec: raise Violation('invalid replay')
        if obj['head']!=l.head or l.export()!=raw: raise Violation('head or canonical mismatch')
        return l

def ev(i,k,tx,a,ref=None): return Event(f'e{i}',k,tx,a,ref or f'synthetic:r{i}')

def example():
    l=Ledger(0)
    events=[ev(1,'POTENTIAL_VALUE','t1',1000),ev(2,'PREDICTED_REVENUE','t1',1000),
            ev(3,'ACCOUNTS_RECEIVABLE','t1',1000),ev(4,'PENDING_PAYMENT','t1',1000),
            ev(5,'SETTLED_REVENUE','t1',1000),ev(6,'COST','c1',300),
            ev(7,'DISPUTE','t1',0),ev(8,'REFUND','t1',200),ev(9,'OWN_TRANSFER_IN','w1',100),
            ev(10,'OWN_TRANSFER_OUT','w2',100),ev(11,'STOP','control',0)]
    outcomes=[l.apply(e, authorized=True) for e in events]
    archive=l.export()
    replay=Ledger.recover(archive,expected_manifest_sha256=hashlib.sha256(archive).hexdigest())
    assert replay.snapshot()==l.snapshot()
    return {'scope':SCOPE,'outcomes':outcomes,'snapshot':l.snapshot(),
            'archive_sha256':hashlib.sha256(archive).hexdigest(),'roundtrip':replay.export()==archive}
if __name__=='__main__': print(json.dumps(example(),indent=2,ensure_ascii=False))
