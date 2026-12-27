"""Reproducible finite synthetic evaluation; no benchmark of general intelligence."""
import hashlib,json,platform,random,resource,time
import reasoning as R
import independent_checks as O
from test_reasoning import kb,cnf,lit

def run():
    report={"version":"0.1.0","scope":"bounded synthetic conditional propositional Horn and CNF tasks; not open-domain AI",
      "python":platform.python_version(),"platform":platform.platform(),"G":R.verify_core(),
      "evaluation_seeds":{"horn":20261227,"cnf":9317},
      "upstream":{"commit":"2d31703ae5dee7f75fb1bc6448c8a27eff10d016","source":"https://github.com/letsgo0226/1317-Hz/blob/2d31703ae5dee7f75fb1bc6448c8a27eff10d016/Anamnesis/anamnesis.py","local_sha256":hashlib.sha256((R.ROOT/"anamnesis_v020.py").read_bytes()).hexdigest()},
      "evaluation":{}}
    rng=random.Random(20261227); atoms=list("ABCDE"); horn=[]
    for _ in range(96):
        facts=[(a,"Synthetic") for a in atoms if rng.randrange(4)==0]
        rules=[(rng.sample(atoms,rng.randint(1,3)),rng.choice(atoms)) for _ in range(rng.randint(0,9))]
        k=kb(facts,rules)
        for q in atoms:horn.append((k,q,O.horn_entails(k,q)))
    rng=random.Random(9317); atoms=list("ABCD"); cases=[]
    for _ in range(48):
        clauses=[[lit(a,rng.choice([True,False])) for a in rng.sample(atoms,rng.randint(0,3))]
                 for _ in range(rng.randint(0,6))]
        c=cnf(atoms,clauses); cases.append((c,O.cnf_oracle(c)))
    # Save independent generated inputs and expected labels with exact digest.
    fixture={"horn":[{"kb":k,"query":q,"expected_entails":v} for k,q,v in horn],
             "cnf":[{"cnf":c,"expected_sat":v} for c,v in cases]}
    data=R.upstream.canonical(fixture)
    (R.ROOT/"evaluation_cases.json").write_bytes(data)
    report["evaluation_cases_sha256"]=R.upstream.H(data)
    for mode in ("python","g"):
        b=R.Backend(mode); t=time.monotonic(); h_ok=0;s_ok=0; statuses={"ENTAILED":0,"NOT_ENTAILED":0,"SAT":0,"UNSAT":0}
        for k,q,expected in horn:
            out=R.entail(k,q,backend=b)
            o=O.verify_horn_result(k,out)
            h_ok+=int(o and (out["status"]=="ENTAILED")==expected)
            statuses[out["status"]]+=1
        for c,expected in cases:
            out=R.solve(c,backend=b)
            s_ok+=int((out["status"]=="SAT")==expected and (out["status"]!="SAT" or O.cnf_model_valid(c,out["assignment"])))
            statuses[out["status"]]+=1
        report["evaluation"][mode]={"horn_correct":h_ok,"horn_total":len(horn),"cnf_correct":s_ok,"cnf_total":len(cases),
           "status_counts":statuses,"wall_seconds_including_oracle_proof_validation":round(time.monotonic()-t,6),**b.stats()}
    report["max_self_rss_kib_linux"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["max_child_rss_kib_linux"]=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(json.dumps(report,indent=2))
    (R.ROOT/"benchmark.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":run()
