"""Bounded offline document conversion and cost accounting. No external actions."""
from pathlib import Path
import csv, io, json, hashlib, subprocess, time, resource
G_SHA='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
G_SOURCE='https://github.com/letsgo0226/1317-Hz/blob/94e7729c0b5235f8cc00042b8d7736ba88ba3280/1317-Hz.sh'
FIELDS=('id','title','body')
MAX_BYTES=50_000 # hex encoding below fits conservative per-argument OS limit
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(records):
    if not isinstance(records,list) or len(records)>1000:raise ValueError("records")
    seen=set()
    for row in records:
        if type(row) is not dict or set(row)!=set(FIELDS):raise ValueError("fields")
        if any(type(v) is not str for v in row.values()):raise ValueError("strings")
        if not row['id'] or row['id'] in seen:raise ValueError("unique ID")
        seen.add(row['id'])
    out=json.dumps(records,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    if len(out)>MAX_BYTES:raise ValueError("size")
    return out
def to_csv(records):
    canonical(records);out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=FIELDS,lineterminator='\n',quoting=csv.QUOTE_ALL)
    writer.writeheader();writer.writerows(records)
    return out.getvalue().encode('utf-8')
def from_csv(data):
    if len(data)>MAX_BYTES*8:raise ValueError("size")
    reader=csv.DictReader(io.StringIO(data.decode('utf-8'),newline=''),strict=True)
    if reader.fieldnames!=list(FIELDS):raise ValueError("header")
    rows=list(reader);canonical(rows)
    return rows
def verified_core(g):
    g=Path(g).resolve();data=g.read_bytes()
    if len(data)!=1317 or digest(data)!=G_SHA:raise ValueError("G integrity")
    def call(*args):return subprocess.check_output(['sh',str(g),*args],timeout=10)
    if call('quine')!=data or call('omega').strip()!=b'True':raise ValueError("G quine")
    if call('decode',call('self').decode().strip())!=data:raise ValueError("G self codec")
    return call
def g_decode_records(call,data):
    # Sentinel encoding is adapter implementing original G's encoding definition.
    if len(data)>MAX_BYTES:raise ValueError('bounded G decode input')
    encoded=hex(int.from_bytes(b'\x01'+data,'big'))
    result=call('decode',encoded)
    if result!=data:raise ValueError("G data decode")
    return result
def hypothetical_net(potential_cents,settled_cents,cost_cents):
    if any(type(v) is not int or v<0 for v in (potential_cents,settled_cents,cost_cents)):
        raise ValueError("nonnegative integer cents")
    return {'potential_cents':potential_cents,'settled_cents':settled_cents,
            'cost_cents':cost_cents,'net_cents':settled_cents-cost_cents}
def run(g,records):
    call=verified_core(g)
    cpu0=time.process_time();wall0=time.perf_counter();child0=resource.getrusage(resource.RUSAGE_CHILDREN)
    orig=canonical(records);output=to_csv(records);back=canonical(from_csv(output))
    if back!=orig:raise ValueError("CSV loss")
    if g_decode_records(call,back)!=orig:raise ValueError("G decode")
    child1=resource.getrusage(resource.RUSAGE_CHILDREN)
    report={'stage':'ST05 bounded offline production',
            'artifact':'UTF-8 canonical JSON to exact CSV roundtrip and original G decode',
            'source':'synthetic records only','records':len(records),'input_bytes':len(orig),
            'csv_bytes':len(output),'input_sha256':digest(orig),'csv_sha256':digest(output),
            'recovered_sha256':digest(back),'g_sha256':G_SHA,'g_source':G_SOURCE,
            'parent_cpu_seconds':time.process_time()-cpu0,
            'child_cpu_seconds':(child1.ru_utime+child1.ru_stime)-(child0.ru_utime+child0.ru_stime),
            'wall_seconds':time.perf_counter()-wall0,'measured_incremental_cash_payment':0,
            'total_economic_cost':'UNKNOWN; device depreciation, power, opportunity, labor and maintenance not measured',
            'demand_evidence':'NONE; no market contacts or price observations',
            'actual_revenue':'NONE_OBSERVED','financial_settlement':'NONE','actual_net':'UNKNOWN',
            'scenarios_simulated':[hypothetical_net(500,0,0),hypothetical_net(500,0,20),hypothetical_net(500,500,20)],
            'scenarios_are_synthetic':True,'level':'COMPUTATIONALLY_TESTED only; market and settlement not validated',
            'claim_bounds':'CSV for structured records only, not OCR, not spreadsheet injection safe, not public deployment'}
    return output,report

def sample_records():return [{'id':'001','title':'示例「文件」','body':'第一行\n第二行, comma, "quote"'},{'id':'002','title':'Metadata','body':'Français / Deutsch / 繁體中文 / 🙂'}]

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--g',default=str(Path(__file__).with_name('1317-Hz.sh')))
    a.add_argument('--out',required=True);args=a.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    records=sample_records();data,report=run(args.g,records)
    (out/'input.json').write_bytes(canonical(records));(out/'document.csv').write_bytes(data)
    (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
