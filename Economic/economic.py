#!/usr/bin/env python3
"""G-Economic bounded synthetic-only accounting model. NOT a PayPal client."""
import argparse, copy, hashlib, json, re, sys
from dataclasses import dataclass, asdict
from pathlib import Path

MAX_MINOR = 10**12
MAX_EVENTS = 512
MAX_ORDERS = 64
CURRENCIES = {"USD":2,"TWD":0,"EUR":2,"JPY":0}
BUCKETS = ("gross","pending","available","reserved","transit","settled","fees","refunds","loss")
KINDS = {
    "capture":("capture_id","order_id","amount","currency","merchant","product","fee"),
    "release":("capture_id",),
    "fulfill":("order_id",),
    "refund":("refund_id","capture_id","amount"),
    "dispute_open":("dispute_id","capture_id","amount"),
    "dispute_close":("dispute_id","outcome"),
    "withdrawal_request":("withdrawal_id","currency","amount"),
    "withdrawal_settle":("withdrawal_id","bank_receipt","currency","amount"),
    "withdrawal_fail":("withdrawal_id",)
}
class Blocked(ValueError):pass
def require(ok,msg):
    if not ok: raise Blocked(msg)
def minor(v,positive=False):
    require(type(v)==int and (1 if positive else 0)<=v<=MAX_MINOR,"invalid minor-unit integer")
    return v
def identifier(x):
    require(type(x)==str and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}",x),"invalid identifier")
    return x
def currency(x):
    require(type(x)==str and x in CURRENCIES,"unsupported currency")
    return x
def parse_minor_amount(code,text):
    """Strict illustrative decimal adapter; no provider requested. Zero-decimal currencies omit dot."""
    code=currency(code); digits=CURRENCIES[code]
    require(type(text)==str and len(text)<=32,"amount text bound")
    pat=r"(0|[1-9][0-9]*)"+(r"\.([0-9]{"+str(digits)+r"})" if digits else "")
    m=re.fullmatch(pat,text);require(m is not None,"currency precision mismatch")
    return minor(int(m[1])*(10**digits)+(int(m[2]) if digits else 0))
def canon(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def H(x):return hashlib.sha256(canon(x)).hexdigest()
def read_json(path):
    p=Path(path)
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=2_000_000,"bounded regular file required")
    def pairs(v):
        s={}
        for k,x in v:
            require(k not in s,"duplicate key");s[k]=x
        return s
    try:return json.loads(p.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(Blocked("non-finite JSON")))
    except RecursionError:raise Blocked("JSON nesting limit") from None

class Ledger:
    def __init__(self,orders):
        require(type(orders)==list and len(orders)<=MAX_ORDERS,"order cap")
        self.orders={}
        self.capture={}
        self.withdrawal={}
        self.dispute={}
        self.refund={}
        self.bank=set()
        self.buckets={c:{k:0 for k in BUCKETS} for c in CURRENCIES}
        self.seen={}
        self.journal=[]
        for o in orders:
            require(type(o)==dict and set(o)=={"id","merchant","product","currency","amount"},"order schema")
            for k in ("id","merchant","product"): identifier(o[k])
            currency(o["currency"]);minor(o["amount"],True)
            require(o["id"] not in self.orders,"duplicate order")
            self.orders[o["id"]]={**o,"capture_id":None,"fulfilled":False}
    def state(self):
        return {"mode":"SYNTHETIC_ONLY","orders":copy.deepcopy(self.orders),"captures":copy.deepcopy(self.capture),
                "refunds":copy.deepcopy(self.refund),"disputes":copy.deepcopy(self.dispute),
                "withdrawals":copy.deepcopy(self.withdrawal),"bank_receipts":sorted(self.bank),
                "buckets":copy.deepcopy(self.buckets),"accepted_events":len(self.journal)}
    def event(self,e):
        # In a real service authentication and provider read-back must happen independently.
        require(type(e)==dict and type(e.get("kind"))==str and e["kind"] in KINDS,"unsupported event")
        k=e["kind"];require(set(e)=={"event_id","kind","source","verified","dry_run",*KINDS[k]},"event schema")
        eid=identifier(e["event_id"])
        require(e["dry_run"] is True and e["verified"] is True and e["source"]==("SYNTHETIC_BANK" if k=="withdrawal_settle" else "SYNTHETIC_PROVIDER"),"synthetic validation required; no live action")
        digest=H(e)
        if eid in self.seen:
            require(self.seen[eid]==digest,"conflicting event id")
            return "DUPLICATE"
        require(len(self.seen)<MAX_EVENTS,"event cap")
        for f in KINDS[k]:
            if f in ("amount","fee"):minor(e[f],f=="amount")
            elif f=="currency":currency(e[f])
            elif f=="outcome":require(e[f] in ("won","lost"),"invalid outcome")
            else:identifier(e[f])
        # Atomic transaction: no partial update on failure, including conservation or bounds check.
        before=copy.deepcopy(self.__dict__)
        try:
            self._transition(k,e)
            self.assert_invariants()
            self.seen[eid]=digest;self.journal.append(copy.deepcopy(e))
        except (ValueError,KeyError) as err:
            self.__dict__=before
            if isinstance(err,KeyError):raise Blocked("unrecognized referenced record") from None
            raise
        return "ACCEPTED"
    def _available(self,b,n):
        require(b["available"]>=n,"insufficient available funds")
        b["available"]-=n
    def _remaining(self,c):
        return c["amount"]-c["refunded"]-c["lost"]-c["reserved"]
    def _transition(self,k,e):
        if k=="capture":
            o=self.orders[e["order_id"]]
            require(o["capture_id"] is None and e["capture_id"] not in self.capture,"duplicate capture")
            require(all(e[f]==o[f] for f in ("amount","currency","merchant","product")),"capture/order mismatch")
            require(e["fee"]<e["amount"],"fee consumes capture")
            c={f:e[f] for f in KINDS[k]};c.update(status="PENDING",refunded=0,lost=0,reserved=0)
            self.capture[e["capture_id"]]=c;o["capture_id"]=e["capture_id"]
            b=self.buckets[e["currency"]];b["gross"]+=e["amount"];b["fees"]+=e["fee"];b["pending"]+=e["amount"]-e["fee"]
        elif k=="release":
            c=self.capture[e["capture_id"]];require(c["status"]=="PENDING","release out of order")
            b=self.buckets[c["currency"]];n=c["amount"]-c["fee"]
            b["pending"]-=n;b["available"]+=n;c["status"]="AVAILABLE"
        elif k=="fulfill":
            o=self.orders[e["order_id"]];require(o["capture_id"] is not None and not o["fulfilled"],"not payable or already fulfilled")
            c=self.capture[o["capture_id"]]
            require(c["status"]=="AVAILABLE" and not (c["refunded"] or c["lost"] or c["reserved"]),"not independently released or adjusted")
            o["fulfilled"]=True  # simulated flag ONLY; no external delivery
        elif k=="refund":
            c=self.capture[e["capture_id"]]
            n=e["amount"];require(c["status"]=="AVAILABLE" and e["refund_id"] not in self.refund and self._remaining(c)>=n,"refund unavailable")
            b=self.buckets[c["currency"]];self._available(b,n);b["refunds"]+=n;c["refunded"]+=n
            self.refund[e["refund_id"]]={"capture_id":e["capture_id"],"amount":n}
        elif k=="dispute_open":
            c=self.capture[e["capture_id"]];n=e["amount"]
            require(c["status"]=="AVAILABLE" and e["dispute_id"] not in self.dispute and self._remaining(c)>=n,"dispute unavailable")
            b=self.buckets[c["currency"]];self._available(b,n);b["reserved"]+=n;c["reserved"]+=n
            self.dispute[e["dispute_id"]]={"capture_id":e["capture_id"],"amount":n,"status":"OPEN"}
        elif k=="dispute_close":
            d=self.dispute[e["dispute_id"]];require(d["status"]=="OPEN","dispute closed")
            c=self.capture[d["capture_id"]];b=self.buckets[c["currency"]];n=d["amount"]
            b["reserved"]-=n;c["reserved"]-=n
            if e["outcome"]=="won":b["available"]+=n
            else:b["loss"]+=n;c["lost"]+=n
            d["status"]=e["outcome"].upper()
        elif k=="withdrawal_request":
            require(e["withdrawal_id"] not in self.withdrawal,"duplicate withdrawal")
            n=e["amount"];b=self.buckets[e["currency"]];self._available(b,n);b["transit"]+=n
            self.withdrawal[e["withdrawal_id"]]={"amount":n,"currency":e["currency"],"status":"IN_TRANSIT"}
        elif k in ("withdrawal_settle","withdrawal_fail"):
            w=self.withdrawal[e["withdrawal_id"]];require(w["status"]=="IN_TRANSIT","withdrawal not in transit")
            b=self.buckets[w["currency"]];n=w["amount"]
            if k=="withdrawal_settle":
                require(e["amount"]==n and e["currency"]==w["currency"] and e["bank_receipt"] not in self.bank,"independent bank evidence mismatch")
                self.bank.add(e["bank_receipt"]);b["settled"]+=n;w["status"]="SETTLED";w["bank_receipt"]=e["bank_receipt"]
            else:b["available"]+=n;w["status"]="FAILED"
            b["transit"]-=n
    def assert_invariants(self):
        for curr,b in self.buckets.items():
            require(all(type(v)==int and 0<=v<=MAX_MINOR for v in b.values()),"bucket bounds")
            require(b["gross"]==sum(b[x] for x in BUCKETS if x!="gross"),"conservation violated")
            caps=[c for c in self.capture.values() if c["currency"]==curr]
            require(b["gross"]==sum(c["amount"] for c in caps),"gross reconciliation")
            require(b["fees"]==sum(c["fee"] for c in caps),"fee reconciliation")
            require(b["pending"]==sum(c["amount"]-c["fee"] for c in caps if c["status"]=="PENDING"),"pending reconciliation")
            require(b["reserved"]==sum(c["reserved"] for c in caps),"dispute reconciliation")
            require(b["refunds"]==sum(c["refunded"] for c in caps),"refund reconciliation")
            require(b["loss"]==sum(c["lost"] for c in caps),"loss reconciliation")
            require(b["transit"]==sum(w["amount"] for w in self.withdrawal.values() if w["currency"]==curr and w["status"]=="IN_TRANSIT"),"transit reconciliation")
            require(b["settled"]==sum(w["amount"] for w in self.withdrawal.values() if w["currency"]==curr and w["status"]=="SETTLED"),"settled reconciliation")
        for cid,c in self.capture.items():
            require(self._remaining(c)>=0,"capture principal over-adjusted")
            o=self.orders[c["order_id"]]
            require(o["capture_id"]==cid and all(o[k]==c[k] for k in ("merchant","product","currency","amount")),"capture linkage")
            require(c["refunded"]==sum(r["amount"] for r in self.refund.values() if r["capture_id"]==cid),"capture refund linkage")
            require(c["reserved"]==sum(d["amount"] for d in self.dispute.values() if d["capture_id"]==cid and d["status"]=="OPEN"),"capture dispute reserve linkage")
            require(c["lost"]==sum(d["amount"] for d in self.dispute.values() if d["capture_id"]==cid and d["status"]=="LOST"),"capture dispute loss linkage")
        for oid,o in self.orders.items():
            require(o["capture_id"] is None or self.capture[o["capture_id"]]["order_id"]==oid,"order linkage")
            require(not o["fulfilled"] or (o["capture_id"] is not None and self.capture[o["capture_id"]]["status"]=="AVAILABLE"),"fulfilled order lacks released payment")
        receipts=[w["bank_receipt"] for w in self.withdrawal.values() if w["status"]=="SETTLED"]
        require(len(receipts)==len(set(receipts)) and set(receipts)==self.bank,"bank receipt linkage")

    def reconcile(self,external):
        require(type(external)==dict and set(external)==set(CURRENCIES),"all currencies required")
        diff={}
        for c,record in external.items():
            require(type(record)==dict and set(record)==set(BUCKETS),"snapshot schema")
            for k,v in record.items():
                minor(v)
                if v!=self.buckets[c][k]:diff[c+"."+k]={"expected":self.buckets[c][k],"observed":v}
        return {"match":not diff,"differences":diff,"mode":"synthetic snapshot comparison only"}

def event(kind,eid,**kw):
    return {"kind":kind,"event_id":eid,"source":"SYNTHETIC_BANK" if kind=="withdrawal_settle" else "SYNTHETIC_PROVIDER","dry_run":True,"verified":True,**kw}
ORDERS=[{"id":"ORDER1","merchant":"TEST_MERCHANT","product":"TEST_SOFTWARE","currency":"USD","amount":300},
        {"id":"ORDER2","merchant":"TEST_MERCHANT","product":"TEST_SOFTWARE","currency":"USD","amount":300}]
EVENTS=[
event("capture","E1",capture_id="CAP1",order_id="ORDER1",amount=300,currency="USD",merchant="TEST_MERCHANT",product="TEST_SOFTWARE",fee=50),
event("capture","E2",capture_id="CAP2",order_id="ORDER2",amount=300,currency="USD",merchant="TEST_MERCHANT",product="TEST_SOFTWARE",fee=50),
event("release","E3",capture_id="CAP1"),event("release","E4",capture_id="CAP2"),
event("fulfill","E5",order_id="ORDER1"),
event("refund","E6",refund_id="REF1",capture_id="CAP1",amount=100),
event("dispute_open","E7",dispute_id="DIS1",capture_id="CAP2",amount=50),
event("dispute_close","E8",dispute_id="DIS1",outcome="lost"),
event("withdrawal_request","E9",withdrawal_id="W1",currency="USD",amount=200),
event("withdrawal_settle","E10",withdrawal_id="W1",bank_receipt="SYNTH_BANK_1",currency="USD",amount=200)]
def replay(orders,events):
    require(type(events)==list and len(events)<=MAX_EVENTS,"event cap")
    L=Ledger(orders)
    for e in events:L.event(e)
    return L

def ceildiv(n,d):return (n+d-1)//d
@dataclass(frozen=True)
class Fiscal:
    # All units synthetic: price/fee USD cents, costs and results TWD integer dollars.
    price_cents:int=300
    fixed_fee_cents:int=30
    fee_bps:int=400
    refund_bps:int=0
    tax_bps:int=500
    fx_num:int=32
    fx_den:int=1
    operating_twd:int=0
    living_twd:int=20000
    reserve_twd:int=2000
    def __post_init__(self):
        for v in asdict(self).values():minor(v)
        require(0<self.price_cents<=1_000_000 and 0<self.fx_num<=1000 and 0<self.fx_den<=1000,"bounded price/fx")
        for k in ("fee_bps","refund_bps","tax_bps"):require(getattr(self,k)<=10000,"basis points cap")
    def calculate(self,units):
        require(type(units)==int and 0<=units<=100_000,"unit cap")
        gross=units*self.price_cents
        fee_per=min(self.price_cents,self.fixed_fee_cents+ceildiv(self.price_cents*self.fee_bps,10000))
        fee=units*fee_per
        # Ceiling conservatively models partial aggregate refunds as a stress assumption.
        refund=ceildiv(gross*self.refund_bps,10000)
        net_cents=gross-fee-refund
        # Floor conversion even for negative net, no floating-point currency rounding.
        twd=net_cents*self.fx_num//(100*self.fx_den)
        taxable=max(0,twd-self.operating_twd)
        estimated_tax=ceildiv(taxable*self.tax_bps,10000)
        surplus=twd-self.operating_twd-self.living_twd-estimated_tax-self.reserve_twd
        return {"units":units,"gross_usd_cents":gross,"fee_usd_cents":fee,"refund_usd_cents":refund,
                "net_usd_cents":net_cents,"converted_twd":twd,"estimated_tax_twd":estimated_tax,
                "operating_twd":self.operating_twd,"living_twd":self.living_twd,"reserve_twd":self.reserve_twd,
                "surplus_twd":surplus}
    def break_even(self,cap=100_000):
        # Refund rounding may cause nonmonotonicities; exact bounded first feasible scan.
        require(type(cap)==int and 0<=cap<=100_000,"search cap")
        for u in range(cap+1):
            if self.calculate(u)["surplus_twd"]>=0:return u
        return None

def tariff_illustration(units):
    """Published rate inputs from documented official research; quote/execution not performed."""
    f=Fiscal(price_cents=300,fixed_fee_cents=30,fee_bps=440,refund_bps=200,tax_bps=500,
             fx_num=312,fx_den=10,operating_twd=1000,living_twd=20000,reserve_twd=2000)
    x=f.calculate(units)
    # Base market FX 32 reduced once by illustrative 2.5% spread; actual offered quote may differ.
    # A withdrawal is hypothetical and only considered when conservative post-fee TWD >=500.
    conversion=max(0,x["converted_twd"]);fee=100; minimum=500
    eligible=conversion-fee>=minimum
    net=conversion-fee if eligible else 0
    return {"assumptions":asdict(f),"tariff_inputs":{"paypal_international_bps":440,"fixed_fee_usd_cents":30,
             "illustrative_reference_twd_per_usd":32,"embedded_fx_margin_bps":250,
             "illustrative_effective_twd_per_usd":"31.2","cross_bank_fee_twd":fee,
             "conservative_net_minimum_twd":minimum},
        "fiscal_before_withdrawal":x,"eligible_hypothetical_withdrawal":eligible,
        "hypothetical_twd_post_bank_fee":net,"surplus_after_bank_fee_if_eligible":x["surplus_twd"]-fee if eligible else None,
        "actual_quote_available":False,"actual_transfer":False,
        "notes":"Current tariff inputs are not guaranteed eligibility or complete fees/taxes. No double FX deduction. Conservative rounding may differ from actual quote. Refund/tax/living/operating are synthetic assumptions; no real income."}
def simulate():
    scenarios={}
    for name,f in {"LOW":Fiscal(refund_bps=1000,fx_num=29,operating_twd=2000),"BASE":Fiscal(refund_bps=200,fx_num=32,operating_twd=1000),"HIGH":Fiscal(refund_bps=0,fx_num=34,operating_twd=500)}.items():
        scenarios[name]={"assumptions":asdict(f),"at_units":[f.calculate(n) for n in (0,50,100,300,500)],"first_break_even_within_10000":f.break_even(10000)}
    return {"mode":"SYNTHETIC_ONLY","tax_rate_and_costs_are_assumptions_not_legal_advice":True,"scenarios":scenarios,"current_tariff_illustrations":[tariff_illustration(n) for n in (0,7,8,50,300,500)],"revenue_guaranteed":False}

def payment_example():
    L=replay(ORDERS,EVENTS);return {"status":L.state(),"reconcile":L.reconcile(L.buckets),"real_operations":False}
def run(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("domain",choices=("economic","payment"));p.add_argument("action")
    p.add_argument("--input",help="local synthetic JSON orders/events/snapshot; no live records")
    args=p.parse_args(argv)
    if args.domain=="economic":
        require(args.action in ("status","simulate","verify"),"unknown economic action")
        require(not args.input,"economic model accepts synthetic defaults only")
        if args.action=="simulate":return simulate()
        if args.action=="status":return {"mode":"SYNTHETIC_ONLY","core_reference":"1317-Hz.sh","current_real_revenue":"UNKNOWN","real_payment_enabled":False}
        out=payment_example();require(out["reconcile"]["match"],"reconcile");return {"mode":"SYNTHETIC_ONLY","model_invariants":True,"example_reconciles":True}
    require(args.action in ("status","reconcile","sandbox","settlement-plan"),"unknown payment action")
    if args.action=="settlement-plan":
        require(not args.input,"settlement plan is read-only synthetic")
        return {"mode":"SYNTHETIC_ONLY","requires_human_authorization":["real merchant verification","provider event signature plus API read-back","bank linking and independent bank statement reconciliation"],"no_transfer":True,"pending_is_not_available":True,"available_is_not_settled":True}
    if args.input:
        x=read_json(args.input);require(type(x)==dict and x.get("mode")=="SYNTHETIC_ONLY" and set(x)<= {"mode","orders","events","snapshot"} and {"mode","orders","events"}<=set(x),"synthetic-only schema")
        L=replay(x["orders"],x["events"])
        if args.action=="reconcile":
            require("snapshot" in x,"synthetic external snapshot required");return L.reconcile(x["snapshot"])
        return L.state()
    return payment_example()
if __name__=="__main__":
    try:print(json.dumps(run(),ensure_ascii=False,indent=2))
    except (ValueError,OSError,KeyError) as e:print("BLOCKED:",e,file=sys.stderr);sys.exit(2)
