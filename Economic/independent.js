#!/usr/bin/env node
'use strict';
// Independent synthetic ledger reference written without invoking Python.
const fs = require('fs');
const req = (v) => { if (!v) throw new Error('blocked'); };
const C=['USD','TWD','EUR','JPY'];
const B=['gross','pending','available','reserved','transit','settled','fees','refunds','loss'];
function canonical(v) {
  if (v===null || typeof v!=='object') return JSON.stringify(v);
  if (Array.isArray(v)) return '['+v.map(canonical).join(',')+']';
  return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}';
}
function runLedger(orders,events) {
  let b=Object.fromEntries(C.map(c=>[c,Object.fromEntries(B.map(k=>[k,0]))]));
  let O=Object.fromEntries(orders.map(o=>[o.id,{...o,cap:null,done:false}]));
  let P={},R={},D={},W={},bank={},seen={};
  const residual=c=>c.amount-c.refunded-c.reserved-c.lost;
  const amount=n=>req(Number.isSafeInteger(n)&&n>0&&n<=1e12);
  const debit=(x,n)=>{req(x.available>=n);x.available-=n;};
  let results=[];
  for(const e of events) {
    let checkpoint=JSON.stringify([b,O,P,R,D,W,bank,seen]);
    try {
      const k=e.kind; req(e.dry_run===true&&e.verified===true&&e.source===(k==='withdrawal_settle'?'SYNTHETIC_BANK':'SYNTHETIC_PROVIDER'));
      if (Object.hasOwn(seen,e.event_id)) { req(seen[e.event_id]===canonical(e));results.push('DUPLICATE');continue; }
      if ('amount' in e) amount(e.amount);
      if ('currency' in e) req(C.includes(e.currency));
      if (k==='capture') {
        let o=O[e.order_id];req(o&&!o.cap&&!P[e.capture_id]);
        req(o.amount===e.amount&&o.currency===e.currency&&o.merchant===e.merchant&&o.product===e.product);
        req(Number.isSafeInteger(e.fee)&&e.fee>=0&&e.fee<e.amount);
        let x=b[e.currency];x.gross+=e.amount;x.fees+=e.fee;x.pending+=e.amount-e.fee;
        o.cap=e.capture_id;P[e.capture_id]={amount:e.amount,currency:e.currency,fee:e.fee,status:'PENDING',refunded:0,reserved:0,lost:0};
      } else if (k==='release') {
        let c=P[e.capture_id];req(c&&c.status==='PENDING');let x=b[c.currency];
        x.pending-=c.amount-c.fee;x.available+=c.amount-c.fee;c.status='AVAILABLE';
      } else if (k==='fulfill') {
        let o=O[e.order_id];req(o&&o.cap&&!o.done);let c=P[o.cap];
        req(c.status==='AVAILABLE'&&c.refunded===0&&c.reserved===0&&c.lost===0);o.done=true;
      } else if (k==='refund'||k==='dispute_open') {
        let c=P[e.capture_id],n=e.amount;req(c&&c.status==='AVAILABLE'&&residual(c)>=n);
        let x=b[c.currency];debit(x,n);
        if(k==='refund') {req(!R[e.refund_id]);R[e.refund_id]=true;c.refunded+=n;x.refunds+=n;}
        else {req(!D[e.dispute_id]);D[e.dispute_id]={capture:e.capture_id,amount:n,open:true};c.reserved+=n;x.reserved+=n;}
      } else if (k==='dispute_close') {
        let d=D[e.dispute_id];req(d&&d.open&&['won','lost'].includes(e.outcome));d.open=false;
        let c=P[d.capture],x=b[c.currency],n=d.amount;c.reserved-=n;x.reserved-=n;
        if(e.outcome==='won')x.available+=n;else {c.lost+=n;x.loss+=n;}
      } else if (k==='withdrawal_request') {
        req(!W[e.withdrawal_id]);let x=b[e.currency];debit(x,e.amount);x.transit+=e.amount;
        W[e.withdrawal_id]={amount:e.amount,currency:e.currency,status:'IN_TRANSIT'};
      } else if(k==='withdrawal_settle'||k==='withdrawal_fail') {
        let w=W[e.withdrawal_id];req(w&&w.status==='IN_TRANSIT');let x=b[w.currency];x.transit-=w.amount;
        if(k==='withdrawal_settle') {
          req(e.currency===w.currency&&e.amount===w.amount&&!bank[e.bank_receipt]);bank[e.bank_receipt]=true;x.settled+=w.amount;w.status='SETTLED';
        } else {x.available+=w.amount;w.status='FAILED';}
      } else req(false);
      for(let c of C) {
        let x=b[c];req(Object.values(x).every(v=>Number.isSafeInteger(v)&&v>=0&&v<=1e12));
        req(x.gross===B.filter(k=>k!=='gross').reduce((n,k)=>n+x[k],0));
      }
      seen[e.event_id]=canonical(e); results.push('ACCEPTED');
    } catch(err) {
      [b,O,P,R,D,W,bank,seen]=JSON.parse(checkpoint);results.push('BLOCKED');
    }
  }
  return {results,buckets:b,fulfilled:Object.fromEntries(Object.entries(O).map(([i,o])=>[i,o.done]))};
}
const big=BigInt, ceil=(n,d)=>(n+d-1n)/d, floor=(n,d)=>n<0n?-ceil(-n,d):n/d, min=(x,y)=>x<y?x:y, max=(x,y)=>x>y?x:y;
function fiscal(params,n) {
  let f=Object.fromEntries(Object.entries(params).map(([k,v])=>[k,big(v)])),u=big(n);
  let gross=u*f.price_cents,fee=u*min(f.price_cents,f.fixed_fee_cents+ceil(f.price_cents*f.fee_bps,10000n)),refund=ceil(gross*f.refund_bps,10000n),net=gross-fee-refund,
    twd=floor(net*f.fx_num,100n*f.fx_den),tax=ceil(max(0n,twd-f.operating_twd)*f.tax_bps,10000n),surplus=twd-f.operating_twd-f.living_twd-f.reserve_twd-tax;
  return Object.fromEntries(Object.entries({units:u,gross_usd_cents:gross,fee_usd_cents:fee,refund_usd_cents:refund,net_usd_cents:net,converted_twd:twd,estimated_tax_twd:tax,operating_twd:f.operating_twd,living_twd:f.living_twd,reserve_twd:f.reserve_twd,surplus_twd:surplus}).map(([k,v])=>[k,Number(v)]));
}
const input=JSON.parse(fs.readFileSync(0,'utf8'));
req(input.payments.length<=1000&&input.fiscal.length<=1000);
process.stdout.write(JSON.stringify({payments:input.payments.map(x=>runLedger(x.orders,x.events)),fiscal:input.fiscal.map(x=>fiscal(x.parameters,x.units))}));
