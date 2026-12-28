"""Reproduce bounded public model verification with fixed Lean, no private data."""
import argparse, pathlib, re, subprocess, sys, os, hashlib, shutil
R=pathlib.Path(__file__).resolve().parent
def run(args,cwd,env=None):
    p=subprocess.run(args,cwd=cwd,env=env,check=False,capture_output=True,text=True,timeout=120)
    s=p.stdout+p.stderr;print(s,end='')
    if p.returncode:raise SystemExit(p.returncode)
    return s
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--lean',required=True)
    p.add_argument('--core',default=str(R.parent/'1317-Hz.sh'))
    a=p.parse_args();a.lean=str(pathlib.Path(shutil.which(a.lean) or a.lean).resolve());core=pathlib.Path(a.core).resolve();env={**os.environ,'OMNI_G':str(core),'PYTHONDONTWRITEBYTECODE':'1'}
    assert core.stat().st_size==1317 and hashlib.sha256(core.read_bytes()).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
    v=run([a.lean,'--version'],R)
    assert 'version 4.19.0' in v and '6caaee842e94' in v
    counts={}
    for name,n in [('OmniSafety.lean',26),('MemoryAndPlan.lean',9)]:
        s=R/'formal'/name
        clean=re.sub(r'(?s)/-.*?-/|--[^\n]*','',s.read_text())
        assert not re.search(r'\b(sorry|admit|axiom|native_decide)\b',clean),name
        assert len(re.findall(r'(?m)^\s*theorem\s+',clean))==n
        out=run([a.lean,'-DwarningAsError=true',name],s.parent)
        ax=re.findall(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",out)
        assert len(set(k for k,_ in ax))==n and len(ax)==n and 'sorryAx' not in out
        assert all({x.strip() for x in d.split(',') if x.strip()} <= {'propext','Classical.choice','Quot.sound'} for _,d in ax)
        counts[name]=n
    t=0
    for folder,n in [('runtime',19),('memory',7),('integration',7)]:
        out=run([sys.executable,'-B','-m','unittest','discover','-v'],R/folder,env)
        assert re.search(r'Ran '+str(n)+r' tests? in',out),folder
        t+=n
    print('OMNI_FORMAL_AUDIT_PASS',counts,sum(counts.values()))
    print('OMNI_PYTHON_TESTS_PASS',t)
    print('OMNI_BOUNDED_ACCEPTANCE_PASS: conditional models only; no private data or external execution')
if __name__=='__main__':main()
