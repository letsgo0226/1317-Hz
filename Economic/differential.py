import random,json,subprocess,copy,hashlib
from dataclasses import asdict
from pathlib import Path
from economic import *
def main():
    root=Path(__file__).resolve().parent; rng=random.Random(1317)
    rows=[]
    # Fixed valid examples, all adjacent swaps, then random adversarial event sequences.
    corpus=[EVENTS,EVENTS+EVENTS]
    for i in range(len(EVENTS)-1):
        t=copy.deepcopy(EVENTS);t[i],t[i+1]=t[i+1],t[i];corpus.append(t)
    for _ in range(200):
        t=[]
        for j in range(rng.randint(1,28)):
            e=copy.deepcopy(rng.choice(EVENTS))
            if rng.randrange(4)==0:e["event_id"]="R"+str(j)
            if rng.randrange(9)==0:e["verified"]=False
            if rng.randrange(9)==0 and "amount" in e:e["amount"]=rng.choice([1,300,301,999])
            if rng.randrange(13)==0 and "currency" in e:e["currency"]="JPY"
            t.append(e)
        corpus.append(t)
    for ev in corpus:rows.append({"orders":ORDERS,"events":ev})
    fiscal_rows=[]
    for _ in range(480):
        f=Fiscal(price_cents=rng.randint(1,1000000),fixed_fee_cents=rng.randint(0,10000),
                 fee_bps=rng.randrange(10001),refund_bps=rng.randrange(10001),tax_bps=rng.randrange(10001),
                 fx_num=rng.randint(1,1000),fx_den=rng.randint(1,1000),operating_twd=rng.randint(0,100000),
                 living_twd=rng.randint(0,200000),reserve_twd=rng.randint(0,10000))
        fiscal_rows.append({"parameters":asdict(f),"units":rng.randint(0,100000)})
    data={"payments":rows,"fiscal":fiscal_rows}
    raw=canon(data);actual=json.loads(subprocess.check_output(["node",str(root/"independent.js")],input=raw,timeout=30))
    counts={"ACCEPTED":0,"DUPLICATE":0,"BLOCKED":0}
    for i,row in enumerate(rows):
        L=Ledger(row["orders"]);r=[]
        for e in row["events"]:
            try:a=L.event(e)
            except Blocked:a="BLOCKED"
            counts[a]+=1;r.append(a)
        expected={"results":r,"buckets":L.buckets,"fulfilled":{k:v["fulfilled"] for k,v in L.orders.items()}}
        assert expected==actual["payments"][i],(i,expected,actual["payments"][i])
    for i,row in enumerate(fiscal_rows):
        expected=Fiscal(**row["parameters"]).calculate(row["units"])
        assert expected==actual["fiscal"][i],(i,expected,actual["fiscal"][i])
    return {"seed":1317,"payment_scenarios":len(rows),"payment_transition_results":counts,"payment_event_count":sum(counts.values()),"fiscal_scenarios":len(fiscal_rows),"input_sha256":hashlib.sha256(raw).hexdigest(),"results_sha256":hashlib.sha256(canon(actual)).hexdigest(),"scope":"independently authored JS model, finite synthetic corpus; provider and bank not accessed"}
if __name__=="__main__":print(json.dumps(main(),indent=2))
