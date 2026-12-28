"""Conservative double-entry synthetic ledger. No network, providers or real money."""
from __future__ import annotations
import hashlib,json,re
MAX_AMOUNT=10**12; MAX_EVENTS=4096; SCOPE='SYNTHETIC_ONLY'
class Rejected(ValueError): pass
def canon(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def ident(x):
    if type(x) is not str or re.fullmatch(r'[A-Za-z0-9_.:-]{1,96}',x) is None:raise Rejected('identifier')
    return x
def minor(x,zero=False):
    if type(x) is not int or not ((0 if zero else 1)<=x<=MAX_AMOUNT):raise Rejected('amount')
    return x
def digest(x):return hashlib.sha256(canon(x)).hexdigest()
def copy(x):return json.loads(canon(x))

class Ledger:
    """Every credit is paired with equal debit; opening balances are explicit fixture reserves."""
    def __init__(self,opening):
        if type(opening) is not dict or not opening or len(opening)>32:raise Rejected('opening accounts')
        for k,v in opening.items():ident(k);minor(v,True)
        if sum(opening.values())>MAX_AMOUNT:raise Rejected('aggregate cap')
        self._opening=copy(opening);self._balances=copy(opening);self._events=[]
        self._ids={};self._sources=set();self._refunds={}
    @property
    def balances(self):return copy(self._balances)
    @property
    def events(self):return copy(self._events)
    @property
    def total(self):return sum(self._balances.values())
    def transfer(self,txid,payer,payee,amount,source,kind='TRANSFER',parent=None):
        for x in (txid,payer,payee,source,kind):ident(x)
        minor(amount)
        if not source.startswith('sim:'):raise Rejected('source must be synthetic')
        if kind not in ('TRANSFER','PAYMENT','REFUND','PRODUCTION','SUBSCRIPTION'):raise Rejected('unsupported kind')
        if parent is not None:ident(parent)
        e=dict(txid=txid,payer=payer,payee=payee,amount=amount,source=source,kind=kind,parent=parent)
        if txid in self._ids:
            if self._ids[txid]!=e:raise Rejected('transaction ID collision')
            return 'DUPLICATE'
        if len(self._events)>=MAX_EVENTS or source in self._sources:raise Rejected('event cap or funding reference reused')
        if payer==payee or payer not in self._balances or payee not in self._balances:raise Rejected('account')
        if self._balances[payer]<amount:raise Rejected('insufficient funds')
        if kind=='REFUND':
            original=self._ids.get(parent)
            if not original or original['kind'] not in ('PAYMENT','SUBSCRIPTION') or payer!=original['payee'] or payee!=original['payer']:
                raise Rejected('refund must reverse a known payment')
            if self._refunds.get(parent,0)+amount>original['amount']:raise Rejected('refund principal exceeded')
        elif parent is not None:raise Rejected('unexpected parent')
        self._balances[payer]-=amount;self._balances[payee]+=amount
        self._events.append(e);self._ids[txid]=e;self._sources.add(source)
        if kind=='REFUND':self._refunds[parent]=self._refunds.get(parent,0)+amount
        assert self.total==sum(self._opening.values()) and min(self._balances.values())>=0
        return 'APPLIED_SYNTHETIC'
    def to_dict(self):
        body=dict(schema='gvm.synthetic.ledger.v1',scope=SCOPE,opening=copy(self._opening),
                  balances=self.balances,events=self.events)
        return dict(body,sha256=digest(body))
    @classmethod
    def from_dict(cls,state):
        if type(state) is not dict or set(state)!={'schema','scope','opening','balances','events','sha256'}:raise Rejected('state schema')
        if state['schema']!='gvm.synthetic.ledger.v1' or state['scope']!=SCOPE:raise Rejected('scope')
        body={k:v for k,v in state.items() if k!='sha256'}
        if digest(body)!=state['sha256']:raise Rejected('integrity mismatch')
        if type(state['events']) is not list or len(state['events'])>MAX_EVENTS:raise Rejected('event count')
        l=cls(state['opening'])
        for e in state['events']:
            if type(e) is not dict or set(e)!={'txid','payer','payee','amount','source','kind','parent'}:raise Rejected('event schema')
            if l.transfer(**e)!='APPLIED_SYNTHETIC':raise Rejected('duplicate stored event')
        if l.to_dict()!=state:raise Rejected('replay mismatch')
        return l
    @classmethod
    def merge(cls,left,right):
        """Identical/prefix-compatible lineage only. Never sum branch balances."""
        a=cls.from_dict(left);b=cls.from_dict(right)
        if a._opening!=b._opening:raise Rejected('different opening funding')
        n=min(len(a._events),len(b._events))
        if a._events[:n]!=b._events[:n]:raise Rejected('divergent branches; reconciliation required')
        return cls.from_dict((a if len(a._events)>=len(b._events) else b).to_dict())
