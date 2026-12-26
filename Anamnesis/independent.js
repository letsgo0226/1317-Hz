// Independent non-LLM finite interpreter; canonical memory requires trusted external digest.
const fs=require('fs'), crypto=require('crypto');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
function closure(k) {
  let result=new Set(k.facts.map(f=>f.atom)), n=0;
  for(let i=0;i<33;i++){
    const next=new Set(result);
    for (const r of k.rules) if(r.if.every(a=>result.has(a)))next.add(r.then);
    if(next.size===result.size)return [...next].sort();
    result=next;n++;
  }
  throw Error('bound');
}
if(input.mode==='infer')console.log(JSON.stringify(input.cases.map(closure)));
else if(input.mode==='restore'){
  const b=Buffer.from(input.archive.code.slice(2),'hex');
  if(!/^01(?:[0-9a-f]{2})*$/.test(input.archive.code)||digest(b)!==input.digest||digest(b)!==input.archive.sha256)throw Error('digest');
  console.log(JSON.stringify(closure(JSON.parse(b.toString('utf8')).kb)));
}else throw Error('unsupported');
