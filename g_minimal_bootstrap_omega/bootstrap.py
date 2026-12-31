#!/usr/bin/env python3
"""Bounded native byte-symbol transcode and verified external interface comparison."""
import hashlib,json,pathlib,subprocess,sys,time,statistics,resource,os
HERE=pathlib.Path(__file__).resolve().parent
CORE=HERE/"1317-Hz.sh" if (HERE/"1317-Hz.sh").is_file() else HERE.parent/"1317-Hz.sh"
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
CAPSULE_SHA="068b48b00f3ca55bf708051a6142ccf89d73dd2cbbb273c6f382e1026a9f2947"
AKASHA_HASH="e8af129646958b95977c30fc363c7ea91fcf804ea98aa1d6c5aa41498fb3053d"
def sha(b): return hashlib.sha256(b).hexdigest()
def verify(p=CORE):
    b=pathlib.Path(p).read_bytes()
    if len(b)!=1317 or sha(b)!=SHA: raise ValueError("G mismatch")
    return b
def call(*args,p=CORE):
    verify(p)
    return subprocess.run(["sh",str(p),*args],capture_output=True,check=True,timeout=12).stdout
def table():
    t=json.loads((HERE/"bootstrap.tm.json").read_text())
    if t["encode"]!=[[0,1,0,3,1],[0,2,0,4,1]] or t["decode"]!=[[0,3,0,1,1],[0,4,0,2,1]] or t["descriptors"]!=[[i,0,i+1,i+1,1] for i in range(7)]: raise ValueError("Table mismatch")
    return t
def run(tape,rules,budget):
    return json.loads(call("run",json.dumps([0,0,tape,rules,budget],separators=(",",":"))))
def transcode(data,reverse=False):
    # Native G transforms actual symbols; blank 0 never represents a bit.
    source=(3,4) if reverse else (1,2); target=(1,2) if reverse else (3,4)
    if len(data)>128 or any(type(x) is not int or x not in source for x in data): raise ValueError("Invalid bounded tape")
    r=run(data,table()["decode" if reverse else "encode"],len(data))
    result=[target[source.index(v)] for v in data]
    if r!=[0,len(data),[[i,v] for i,v in enumerate(result)],True]: raise ValueError("Unexpected native state")
    return result
def markers():
    r=run([],table()["descriptors"],7)
    if r!=[7,7,[[i,i+1] for i in range(7)],True]: raise ValueError("Bad descriptor prefix")
    return r
def native_check():
    b=verify()
    if call("quine")!=b or call("decode",call("self").decode().strip())!=b: raise ValueError("Native self reconstruction")
    data=[1,2,2,1,1,2,1,2]
    if transcode(transcode(data),True)!=data: raise ValueError("Native tape roundtrip")
    return markers()
def capsule_check():
    p=HERE/"capsule.sh"; raw=p.read_bytes()
    if len(raw)!=1698 or sha(raw)!=CAPSULE_SHA: raise ValueError("Capsule mismatch")
    q=subprocess.run(["sh",str(p),"quine"],capture_output=True,check=True,timeout=15).stdout
    if q!=verify(): raise ValueError("Reconstructed G mismatch")
    return {"bytes":len(raw),"loader_bytes":len(raw)-1317,"sha256":sha(raw)}
def akasha_check(d):
    d=pathlib.Path(d); m=(d/"SHA256SUMS").read_bytes()
    if sha(m)!=AKASHA_HASH: raise ValueError("Unrecognized Akasha version")
    for line in m.decode().splitlines():
        h,n=line.split("  ",1)
        if "/" in n or sha((d/n).read_bytes() if (d/n).exists() or n!="1317-Hz.sh" else verify())!=h: raise ValueError("Akasha payload mismatch")
    return {"manifest_sha256":sha(m),"memory_accessed":False,"network_invoked":False}
def benchmark(fn,n=3):
    elapsed=[]
    for _ in range(n):
        start=time.perf_counter();fn();elapsed.append(round(time.perf_counter()-start,6))
    return {"seconds":elapsed,"median_seconds":statistics.median(elapsed),"host_child_peak_rss_kib_cumulative":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,"runs":n}
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--akasha",type=pathlib.Path,required=True);p.add_argument("--measure",action="store_true");a=p.parse_args()
    out={"native":native_check(),"capsule":capsule_check(),"external":akasha_check(a.akasha),"AFCC":"UNPROVEN","model_loaded":False}
    if a.measure: out["native_timing"]=benchmark(native_check);out["capsule_timing"]=benchmark(capsule_check)
    print(json.dumps(out,indent=2))
if __name__=="__main__": main()
