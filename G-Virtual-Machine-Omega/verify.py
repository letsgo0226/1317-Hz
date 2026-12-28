import os,pathlib,re,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
def run(args,cwd=here):
    subprocess.run(args,cwd=cwd,check=True)
def audit(log,namespace,count):
    lines=[x for x in log.splitlines() if x.startswith("'"+namespace+".")]
    assert len(lines)==count,(namespace,len(lines))
    for x in lines:
        m=re.search(r"axioms: \[(.*)\]",x)
        if m:
            assert set(m[1].split(", "))<={"propext","Classical.choice","Quot.sound"},x
        else:assert x.endswith("does not depend on any axioms"),x
    assert "sorryAx" not in log
def check_source(p):
    s=p.read_text()
    s=re.sub(r"(?s)/-.*?-/", "",re.sub(r"--[^\n]*", "",s))
    assert not re.search(r"\b(sorry|admit|axiom|native_decide)\b",s)
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="mathlib-log":
        check_source(here/"formal/MathlibBridge.lean")
        audit(pathlib.Path(sys.argv[2]).read_text(),"GVMMathlib",3)
        print("GVM_MATHLIB_AUDIT_PASSED")
        raise SystemExit(0)
    import hashlib, json
    evidence=json.loads((here/'evidence/production.json').read_text())
    for name,key in [('input.json','input_sha256'),('document.csv','output_sha256')]:
        assert hashlib.sha256((here/'evidence'/name).read_bytes()).hexdigest()==evidence[key],name
    print('GVM_BYTE_WITNESS_VERIFIED')
    run(["sh","install.sh"])
    run([sys.executable,"-B","-m","unittest","discover","-s","tests","-v"])
    run([sys.executable,"-B","-m","gvm.gvm_mathprod","../1317-Hz.sh"])
    run([sys.executable,"-B","-m","unittest","-v"],here/"upstream-gloop")
    run(["sh","run.sh","demo"])
    run(["sh","run.sh","wheel"])
    run([sys.executable,"-B","../formal/ST19/modal_causal.py"])
    if "--python-only" not in sys.argv:
        check_source(here/"formal/GVM.lean")
        p=subprocess.run([os.environ.get("LEAN","lean"),"-DwarningAsError=true",str(here/"formal/GVM.lean")],
                         cwd=here,check=True,capture_output=True,text=True)
        print(p.stdout,end="")
        assert not p.stderr
        audit(p.stdout,"GVM",30)
        print("GVM_STD_AUDIT_PASSED")
    print("GVM_PYTHON_AUDIT_PASSED")
