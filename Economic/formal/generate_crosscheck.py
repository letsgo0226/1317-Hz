#!/usr/bin/env python3
"""Generate finite, synthetic Python/Lean comparison fixtures; never live IO."""
from pathlib import Path
import hashlib,json,sys,importlib.util
model = Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location("economic_model_checked",model)
m=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=m
spec.loader.exec_module(m)
ROOT=Path(__file__).resolve().parent
L=['import «G-Economic-Omega»','set_option maxRecDepth 12000','set_option maxHeartbeats 4000000',
   'open GPayment', 'open GFiscal',
   'def bucketProjection (s : GPayment.Ledger) : List Nat :=',
   '  [s.gross,s.pending,s.available,s.reserved,s.transit,s.bank,s.fees,s.refunded,s.lost]',
   'def flagProjection (s : GPayment.Ledger) : List Bool := [s.captured,s.released,s.fulfilled]']
def arr(x):return '['+','.join(str(e).lower() if isinstance(e,bool) else str(e) for e in x)+']'
def t(x):return "(" + str(x) + ")" if x<0 else str(x)
payment_cases=0; rejected=0; duplicate=0; accepted=0
for amount in (3,25,300):
  for fee in sorted({0,1,amount-1}):
    for variant in ('settle','fail','won','lost'):
      o={'id':'ORDER','merchant':'MERCHANT','product':'PRODUCT','currency':'USD','amount':amount}
      ledger=m.Ledger([o])
      code=[]; eid=0; net=amount-fee
      def add(k,lean,**kw):
          global accepted,rejected,duplicate,payment_cases
          nonlocal_dummy=None
          idx=len(code)+1
          e=m.event(k,'E'+str(idx),**kw)
          try:
            status=ledger.event(e)
            if status=='DUPLICATE':duplicate+=1
            else:accepted+=1
          except m.Blocked:
            rejected+=1
          code.append(f'⟨{idx},true,{lean}⟩')
          validate()
          return e
      def validate():
          global payment_cases
          b=ledger.buckets['USD']
          caps=ledger.capture
          c=caps.get('CAP')
          flags=[bool(c),bool(c and c['status']=='AVAILABLE'),ledger.orders['ORDER']['fulfilled']]
          lname=f'state{payment_cases}'
          terms=f'⟨1,2,840,3,{amount}⟩'
          L.append(f'def {lname} : GPayment.Ledger := GPayment.run {terms} GPayment.zero [{",".join(code)}]')
          L.append(f'example : bucketProjection {lname} = {arr([b[x] for x in m.BUCKETS])} := by decide')
          L.append(f'example : flagProjection {lname} = {arr(flags)} := by decide')
          payment_cases+=1
      # wrong currency, pre-payment attempted fulfillment, then capture.
      add('capture',f'.capture ⟨1,2,901,3,{amount}⟩ {fee}',capture_id='WRONG',order_id='ORDER',amount=amount,currency='TWD',merchant='MERCHANT',product='PRODUCT',fee=fee)
      add('fulfill','.fulfill',order_id='ORDER')
      e=add('capture',f'.capture ⟨1,2,840,3,{amount}⟩ {fee}',capture_id='CAP',order_id='ORDER',amount=amount,currency='USD',merchant='MERCHANT',product='PRODUCT',fee=fee)
      assert ledger.event(e)=='DUPLICATE'
      duplicate+=1;code.append(code[-1]);validate()
      add('fulfill','.fulfill',order_id='ORDER')
      add('release','.release',capture_id='CAP')
      add('fulfill','.fulfill',order_id='ORDER')
      if variant in ('won','lost'):
          n=min(net,2)
          add('dispute_open',f'.disputeOpen {n}',capture_id='CAP',dispute_id='D',amount=n)
          add('dispute_close',f'.disputeClose {n} {str(variant=="won").lower()}',dispute_id='D',outcome=variant)
      else:
          n=min(net,2)
          add('withdrawal_request',f'.withdrawal {n} 0 true',withdrawal_id='W',currency='USD',amount=n)
          if variant=='settle':
              add('withdrawal_settle',f'.settlement {n}',withdrawal_id='W',bank_receipt='SYNTHETIC_BANK_1',currency='USD',amount=n)
          else:
              add('withdrawal_fail',f'.withdrawalFail {n}',withdrawal_id='W')
      if ledger.buckets['USD']['available']>=1:
          add('refund','.refund 1',capture_id='CAP',refund_id='R',amount=1)
      n=ledger.buckets['USD']['available']+1
      add('withdrawal_request',f'.withdrawal {n} 0 true',withdrawal_id='TOO_MUCH',currency='USD',amount=n)

fiscal_cases=0
for name,p in [('low',m.Fiscal(refund_bps=1000,fx_num=29,operating_twd=2000)),
               ('base',m.Fiscal(refund_bps=200,fx_num=32,operating_twd=1000)),
               ('high',m.Fiscal(refund_bps=0,fx_num=34,operating_twd=500)),
               ('negativeStress',m.Fiscal(refund_bps=10000,fx_num=32,operating_twd=1000))]:
    if name=='negativeStress':
        L.append('def negativeStress : GFiscal.Parameters := ⟨300,30,400,10000,500,32,1,1000,20000,2000⟩')
    else:name='GFiscal.'+name
    for n in (0,1,50,100,300,500):
        x=p.calculate(n)
        for lean,k in [('gross','gross_usd_cents'),('fees','fee_usd_cents'),('refunds','refund_usd_cents'),('netCents','net_usd_cents'),('converted','converted_twd'),('estimatedTax','estimated_tax_twd'),('surplus','surplus_twd')]:
            L.append(f'example : GFiscal.{lean} {name} {n} = {t(x[k])} := by decide')
            fiscal_cases+=1
    for cap in (100,400):
        k=p.break_even(cap)
        L.append(f'example : GFiscal.breakEven {name} {cap} = '+('none' if k is None else 'some '+str(k))+' := by decide')
        fiscal_cases+=1

out=ROOT/'Crosscheck.lean';out.write_text('\n'.join(L)+'\n')
report={'python_source_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'payment_state_cases':payment_cases,
        'payment_projection_equalities':payment_cases*2,'python_accepted':accepted,'python_rejected':rejected,
        'python_duplicate':duplicate,'fiscal_equalities':fiscal_cases,
        'note':'Finite synthetic projections only. Single transaction, one USD currency; fee at capture, zero withdrawal fee. Python rejects malformed payloads and records transaction identifiers; Lean uses a smaller aggregate state and may consume authenticated but semantically rejected event IDs. IDs, source auth, records, and Python source-level complete refinement are not universally proved. All scenarios use synthetic evidence.'}
(ROOT/'evidence/crosscheck-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
