"""Offline USD reconciliation. Input is a complete ordered history."""
import json, subprocess, hashlib, sys, re
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parent
G = (ROOT/'1317-Hz.sh').read_bytes()
PIN = '94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'

def check(ok, why):
    if not ok:
        raise ValueError(why)

def execute(src,*args):
    check(hashlib.sha256(src).hexdigest()==PIN,'G 指紋不符')
    return subprocess.check_output(['/bin/bash','--noprofile','--norc','-c',src,'G',*args],
        env={'PATH':'/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin'},timeout=8)

def feedback(src,state,delta):
    nxt=execute(src,'quine')
    check(nxt==src,'蒯因輸出改變')
    # state 1 persists after a decline until a positive movement
    rules=[[q,s,int(s==1 or (s==2 and q==1)),s,1]
           for q in (0,1) for s in (1,2,3)]
    symbol=2+(delta>0)-(delta<0)
    out=json.loads(execute(nxt,'run',json.dumps([state,0,[symbol],rules,1])))
    check(out[1:]==[1,[[0,symbol]],True] and out[0] in (0,1),'G 未正常停止')
    return nxt,out[0]

def ledger(periods):
    seen={}
    total=0
    for events in periods:
        for key,kind,cents in events:
            check(type(key)==str and key.strip() and type(cents)==int and cents>0
                  and kind in ('receipt','fee','refund','cost'),'模擬交易格式錯誤')
            if key in seen:
                check(seen[key]==(kind,cents),'同一識別碼有不同內容')
                continue
            seen[key]=(kind,cents)
            total+=cents if kind=='receipt' else -cents
        yield total

def snapshots(records):
    owner=None
    prev=None
    for item in records:
        account=item['account_id']
        check(isinstance(account,str) and account.strip() and
              (owner is None or owner==account),'帳戶不符')
        owner=account
        stamp=datetime.fromisoformat(item['as_of_time'].replace('Z','+00:00'))
        check(stamp.tzinfo is not None,'缺少時區')
        stamp=stamp.astimezone(timezone.utc)
        rows=[x for x in item['balances'] if x['currency']=='USD']
        check(len(rows)==1,'需要唯一 USD 餘額')
        money=rows[0]['available_balance']
        check(money['currency_code']=='USD' and re.fullmatch(r'-?[0-9]{1,18}(?:[.][0-9]{1,2})?',money['value']),'USD 格式錯誤')
        cents=int(Decimal(money['value'])*100)
        if prev==(stamp,cents):
            continue
        check(prev is None or stamp>prev[0],'時間順序或快照衝突')
        prev=stamp,cents
        yield cents

def report(data):
    prev=data[0]
    src,state=G,0
    results=[]
    for i,total in enumerate(data[1:],1):
        delta=total-prev
        src,state=feedback(src,state,delta)
        results.append((i,total,delta,state))
        prev=total
    return results

def main(args):
    if args and args[0]=='snapshots':
        values=list(snapshots(json.loads(Path(p).read_text()) for p in args[1:]))
        label='本機快照｜可用餘額變化，未驗證來源'
    else:
        check(len(args)<=1,'參數錯誤')
        path=Path(args[0]) if args else ROOT/'demo.json'
        values=[0]+list(ledger(json.loads(path.read_text())))
        label='離線模擬｜不代表真實資金'
    check(len(values)>1,'至少需要一個比較期間')
    results=report(values)
    print(label,'USD  起點',Decimal(values[0])/100)
    for i,total,delta,state in results:
        print(f'第 {i} 期  餘額 {Decimal(total)/100:.2f}  變動 {Decimal(delta)/100:+.2f}  G 建議', '核對明細' if state else '繼續觀察')
    print('逐期嚴格增加', '是' if all(row[2]>0 for row in results) else '否')
if __name__=='__main__':
    main(sys.argv[1:])
