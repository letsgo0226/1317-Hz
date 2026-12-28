import os,pathlib,re,subprocess,sys,hashlib
here=pathlib.Path(__file__).resolve().parent
def audit(log,prefix,count):
    lines=[x for x in log.splitlines() if x.startswith("'"+prefix)]
    assert len(lines)==count,(prefix,len(lines))
    for x in lines:
        m=re.search(r"axioms: \[(.*)\]",x)
        if m:assert set(m[1].split(", "))<={"propext","Classical.choice","Quot.sound"},x
        else:assert x.endswith("does not depend on any axioms"),x
    assert "sorryAx" not in log
def check_source(p):
    s=re.sub(r"(?s)/-.*?-/", "",re.sub(r"--[^\n]*","",p.read_text()))
    assert not re.search(r"\b(sorry|admit|axiom|native_decide)\b",s),p
def run(args,cwd=here):
    subprocess.run(args,cwd=cwd,check=True)
def main():
    g=(here.parent/"1317-Hz.sh").read_bytes()
    assert len(g)==1317 and hashlib.sha256(g).hexdigest()=="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
    if len(sys.argv)==3 and sys.argv[1]=="mathlib-log":
        for p in (here/"mathlib").glob("*.lean"):check_source(p)
        audit(pathlib.Path(sys.argv[2]).read_text(),"GInfinity.",35)
        print("INFINITY_MATHLIB_AUDIT_PASSED");return
    run([sys.executable,"-B","-m","unittest","discover","-s","tests","-v"])
    run([sys.executable,"-B","test_infinity.py",str(here.parent/"1317-Hz.sh")],here/"src/registry")
    run([sys.executable,"-B","-m","unittest","-v"],here/"src/timeline")
    run([sys.executable,"-B","experiment.py"],here/"src/timeline")
    names={"EconomicConservation":6,"InfinityOmega":2,"InformationPreservation":3,"QuineIdentity":3,"ResourceBound":5,"ReversibleEncoding":3,"UniversalDeployment":4,"VirtualMachineHierarchy":5}
    count=0
    for name,n in names.items():
        p=here/"formal"/(name+".lean");check_source(p)
        r=subprocess.run([os.environ.get("LEAN","lean"),"-DwarningAsError=true",str(p)],capture_output=True,text=True,cwd=here)
        print(r.stdout,end="");print(r.stderr,end="");r.check_returncode()
        assert not r.stderr
        audit(r.stdout,"Infinity",n);count+=n
    assert count==31
    print("INFINITY_STD_AUDIT_PASSED")
    print("INFINITY_PYTHON_AUDIT_PASSED")
if __name__=="__main__":main()
