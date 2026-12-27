"""Offline product and value-creation gate. No payment, networking, release, or authority acquisition."""
from pathlib import Path
import hashlib,subprocess,json,sys,itertools,zipfile,re,posixpath
ROOT=Path(__file__).resolve().parent
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
def H(x):return hashlib.sha256(x).hexdigest()
def core():
    b=(ROOT/'core/1317-Hz.sh').read_bytes()
    if len(b)!=1317 or H(b)!=SHA:raise ValueError('immutable G mismatch')
    return b
def g(*args):
    core()
    return subprocess.check_output(['sh',str(ROOT/'core/1317-Hz.sh'),*args],timeout=10)
def readiness(flags):
    """All seven independent preconditions: product quality, license, security,
    purchase authorization, payment confirmation, delivery integrity, and user rights."""
    if type(flags)!=int or not 0<=flags<128:raise ValueError('flag range')
    return (flags & 127)==127
def g_gate():
    cases=list(range(128))
    trans=[[0,v,0,int(readiness(v)),1] for v in cases]
    out=json.loads(g('run',json.dumps([0,0,cases,trans,128])))
    got=[v for _,v in out[2]]
    assert got==[int(readiness(v)) for v in cases]
    return {'actual_G_tape_cells':len(cases),'accepted_combinations':sum(got),'denied_combinations':len(got)-sum(got),'live_delivery':False}
def verify_zip(p):
    with zipfile.ZipFile(p) as z:
        names=set(z.namelist())
        assert len(names)==len(z.namelist());assert z.testzip() is None
        manifests=sorted(n for n in z.namelist() if n=='SHA256SUMS' or n.endswith('/SHA256SUMS'))
        count=0
        for root in manifests:
            base=posixpath.dirname(root)
            for line in z.read(root).decode().splitlines():
                if not line.strip():continue
                h,n=line.split('  ',1)
                n=posixpath.normpath(posixpath.join(base,n))
                assert n in names and H(z.read(n))==h,(p,n)
                count+=1
        return {'name':p.name,'archive_sha256':H(p.read_bytes()),'manifest_entries':count,'manifest_files':len(manifests),'integrity_pass':True,
        'scope':'content integrity, not current service availability, real payment or demand'}
def cost_scenarios():
    # Arbitrary synthetic figures: compare capex / unit cost, no measured hardware price/power claims.
    # If local per-task cost >= cloud marginal cost, positive capex cannot break even through variable savings.
    out=[]
    for capital in (0,300000,1500000):
        for c_cloud in (0,50,150):
            for c_local in (0,20,100):
                saving=c_cloud-c_local
                n=(capital+saving-1)//saving if saving>0 else (0 if capital==0 and saving>=0 else None)
                out.append({'capital_twd_cents':capital,'cloud_per_task_twd_cents':c_cloud,'local_per_task_twd_cents':c_local,'break_even_tasks':n,'synthetic_not_quote':True})
    return out
def main():
    b=core();assert g('quine')==b and g('decode',g('self').strip().decode())==b and g('omega').strip()==b'True'
    src=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'history'
    result={'core_bytes':len(b),'sha256':H(b),'self_decode':True,'quine':True,'omega':True,'product_gate':g_gate(),'hardware_cost_scenarios':cost_scenarios(),'prior_integrity':[verify_zip(p) for p in sorted(src.glob('*.zip'))]}
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
