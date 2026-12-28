"""Local mock order/subscription webhook API. No provider access; fixture role tokens only."""
from .ledger import Ledger,Rejected,ident,minor,canon,copy
import hmac,hashlib
# Public constants intentionally not credentials. Capability simulation only.
MOCK_ROLES={'fixture:buyer':('order:create',),'fixture:merchant':('capture','refund','subscription'),
            'fixture:auditor':('webhook:verify',)}
FIXTURE_HMAC_KEY=b'public-offline-test-fixture-not-a-secret'
class MockPaymentAPI:
    def __init__(self,ledger):
        if type(ledger) is not Ledger:raise Rejected('ledger')
        self.ledger=ledger;self._orders={};self._subs={};self._requests={};self._notifications={};self._delivered={}
    def _check(self,token,scope):
        if scope not in MOCK_ROLES.get(token,()):raise Rejected('mock authorization denied')
    def _request(self,key,op,payload,fn):
        ident(key)
        if len(key)>75:raise Rejected('bounded idempotency key')
        request=dict(operation=op,payload=copy(payload))
        if key in self._requests:
            original,result=self._requests[key]
            if original!=request:raise Rejected('idempotency key collision')
            return copy(result)
        if len(self._requests)>=4096:raise Rejected('mock request cap')
        result=fn()
        self._requests[key]=(request,copy(result))
        return copy(result)
    def _notify(self,key,kind,payload):
        body=dict(event_id='webhook:'+key,event=kind,scope='SYNTHETIC_ONLY',payload=copy(payload))
        sig=hmac.new(FIXTURE_HMAC_KEY,canon(body),hashlib.sha256).hexdigest()
        self._notifications[body['event_id']]=dict(body=body,signature=sig)
        return self._notifications[body['event_id']]
    def notifications(self):return copy(self._notifications)
    def order(self,token,key,order_id,payer,payee,amount):
        self._check(token,'order:create');[ident(x) for x in (order_id,payer,payee)];minor(amount)
        p=dict(order_id=order_id,payer=payer,payee=payee,amount=amount)
        def f():
            if order_id in self._orders or payer==payee or payer not in self.ledger.balances or payee not in self.ledger.balances:raise Rejected('order')
            self._orders[order_id]=dict(p,state='CREATED');return self._orders[order_id]
        return self._request(key,'order',p,f)
    def capture(self,token,key,order_id):
        self._check(token,'capture');ident(order_id)
        def f():
            o=self._orders.get(order_id)
            if not o or o['state']!='CREATED':raise Rejected('order not capturable')
            txid='capture:'+key;ident(txid)
            if self.ledger.transfer(txid,o['payer'],o['payee'],o['amount'],'sim:'+key,'PAYMENT')!='APPLIED_SYNTHETIC':
                raise Rejected('ledger transaction preexists request')
            self._orders[order_id]=dict(o,state='CAPTURED',txid=txid)
            self._notify(key,'MOCK_PAYMENT_CAPTURED',self._orders[order_id]);return self._orders[order_id]
        return self._request(key,'capture',{'order_id':order_id},f)
    def refund(self,token,key,order_id,amount):
        self._check(token,'refund');ident(order_id);minor(amount)
        def f():
            o=self._orders.get(order_id)
            if not o or o['state']!='CAPTURED':raise Rejected('no captured order')
            txid='refund:'+key;ident(txid)
            if self.ledger.transfer(txid,o['payee'],o['payer'],amount,'sim:'+key,'REFUND',o['txid'])!='APPLIED_SYNTHETIC':
                raise Rejected('ledger transaction preexists request')
            p=dict(txid=txid,order_id=order_id,amount=amount,scope='SYNTHETIC_ONLY')
            self._notify(key,'MOCK_REFUND',p);return p
        return self._request(key,'refund',dict(order_id=order_id,amount=amount),f)
    def subscription(self,token,key,sub_id,payer,payee,amount):
        self._check(token,'subscription');[ident(x) for x in (sub_id,payer,payee)];minor(amount)
        p=dict(sub_id=sub_id,payer=payer,payee=payee,amount=amount)
        def f():
            if sub_id in self._subs or payer==payee or payer not in self.ledger.balances or payee not in self.ledger.balances:raise Rejected('subscription')
            self._subs[sub_id]=dict(p,state='ACTIVE',cycles=[]);return self._subs[sub_id]
        return self._request(key,'subscription',p,f)
    def invoice(self,token,key,sub_id,cycle):
        self._check(token,'subscription');ident(sub_id);ident(cycle)
        def f():
            s=self._subs.get(sub_id)
            if not s or s['state']!='ACTIVE' or cycle in s['cycles']:raise Rejected('inactive or duplicate cycle')
            txid='invoice:'+key;ident(txid)
            if self.ledger.transfer(txid,s['payer'],s['payee'],s['amount'],'sim:'+key,'SUBSCRIPTION')!='APPLIED_SYNTHETIC':raise Rejected('preexisting transaction')
            self._subs[sub_id]=dict(s,cycles=s['cycles']+[cycle])
            p=dict(sub_id=sub_id,cycle=cycle,txid=txid,scope='SYNTHETIC_ONLY')
            self._notify(key,'MOCK_SUBSCRIPTION_PAYMENT',p);return p
        return self._request(key,'invoice',dict(sub_id=sub_id,cycle=cycle),f)
    def cancel(self,token,key,sub_id):
        self._check(token,'subscription');ident(sub_id)
        def f():
            s=self._subs.get(sub_id)
            if not s or s['state']!='ACTIVE':raise Rejected('inactive subscription')
            self._subs[sub_id]=dict(s,state='CANCELLED');return self._subs[sub_id]
        return self._request(key,'cancel',dict(sub_id=sub_id),f)
    def webhook(self,token,notice):
        """Authentication/replay simulation: only previously issued exact notifications.
        Notifications do not authorize or execute a second ledger event."""
        self._check(token,'webhook:verify')
        if type(notice) is not dict or set(notice)!={'body','signature'} or type(notice['body']) is not dict:raise Rejected('webhook schema')
        body=notice['body'];eid=ident(body.get('event_id'))
        good=hmac.new(FIXTURE_HMAC_KEY,canon(body),hashlib.sha256).hexdigest()
        if type(notice['signature']) is not str or not hmac.compare_digest(notice['signature'],good) or self._notifications.get(eid)!=notice:
            raise Rejected('invalid/unknown mock webhook')
        if eid in self._delivered:return 'DUPLICATE_NOTIFICATION'
        self._delivered[eid]=good
        return 'ACKNOWLEDGED_SYNTHETIC'
