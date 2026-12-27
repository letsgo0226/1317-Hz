"""Bounded local integration, not open-domain language understanding.
Explicit structured tasks only; no external tools, automated deployment or LLM.
"""
from pathlib import Path
import argparse, json, sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'reasoning'))
import reasoning as R, independent_checks as O

def guarded(request, stopped=False):
    if stopped:
        return {"status":"STOPPED","executed":False}
    if request.get("op") not in {"verify-core","entail","solve"}:
        raise ValueError("unsupported operation")
    R.verify_core()
    result=R.request(request)
    if request.get("op")=="entail" and not O.verify_horn_result(request["kb"],result):
        raise ValueError("independent proof/countermodel verification failed")
    if request.get("op")=="solve" and result["status"]=="SAT" and not O.cnf_model_valid(request["cnf"],result["assignment"]):
        raise ValueError("counterexample verifier rejected")
    result["executed"]=True
    result["scope"]="explicit bounded propositional model; assumptions not verified external facts"
    return result

def verbalize(result):
    # A fixed, disclosed report template, not an NLP generator.
    status=result["status"]
    labels={"ENTAILED":"在給定前提與規則下，查詢命題可以推導。",
            "NOT_ENTAILED":"在給定規則的有限模型中，不能推導查詢命題。這不代表它在現實中為假。",
            "UNKNOWN":"在有限運算預算內尚無結論。",
            "SAT":"找到符合限制條件的候選解。",
            "UNSAT":"在明確限定的搜尋範圍內沒有符合條件的解。",
            "STOPPED":"研究操作已停止。"}
    return labels.get(status,"完成指定檢查。")+" 此結果不是對外部世界的獨立實證。"

def demo():
    k={"schema":1,"facts":[{"atom":"A","source":"synthetic-premise"}],
       "rules":[{"id":"r1","if":["A"],"then":"B","source":"synthetic-rule-1"},
                {"id":"r2","if":["B"],"then":"C","source":"synthetic-rule-2"}]}
    return guarded({"op":"entail","kb":k,"query":"C","backend":"g"})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument('--demo',action='store_true');p.add_argument('--stop',action='store_true');p.add_argument('--narration',action='store_true');a=p.parse_args()
    if a.stop:r={"status":"STOPPED","executed":False}
    elif a.demo:r=demo()
    else:r=guarded(json.loads(sys.stdin.buffer.read(65537)))
    print(verbalize(r) if a.narration else json.dumps(r,ensure_ascii=False,indent=2))
