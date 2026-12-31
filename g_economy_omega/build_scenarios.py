from fractions import Fraction as F
from cost_model import Cost,CATEGORIES
from revenue_simulator import simulate,pareto
import json
def d(xs):return dict(zip(CATEGORIES,xs))
scenarios=[
 ("conservative",1000,10,300,[700,0,200,100,300,3000,1000,2000],[1,0,0,1,0,0,0,0],[4,0,1,1,1,5,0,0],F(1,10),F(1,10)),
 ("base",1000,100,300,[700,0,200,100,300,3000,1000,2000],[1,0,0,1,0,0,0,0],[4,0,1,1,1,5,0,0],F(3,100),F(1,20)),
 ("optimistic",2000,300,300,[1200,0,300,200,500,4000,1000,2000],[1,0,0,1,0,0,0,0],[4,0,1,1,1,5,0,0],F(1,100),F(1,20))]
out=[]
for name,free,paid,price,fixed,fu,pu,refund,reserve in scenarios:
    c=Cost(d(fixed),d(fu),d(pu))
    args=dict(price=price,fee_rate=F(44,1000),fixed_fee=30,refund_rate=refund,reserve_rate=reserve,withdrawal=100)
    out.append({"scenario":name,"free_units":free,"paid_units":paid,"cost_fixed":c.fixed,"cost_free_unit":c.per_free,"cost_paid_unit":c.per_paid,"assumptions":args,
        "result":simulate(c,free,paid,**args),
        "demand_sensitivity":[{"paid":n,"net_after_reserve":simulate(c,free,n,**args)["net_after_reserve"]} for n in (0,10,50,100,300)]})
obj={"local_free":(3,3,2,1,2),"hybrid_paid_optional":(3,3,3,2,2),"paid_only":(0,1,2,3,3),"unfunded_cloud":(3,2,0,0,1)}
print(json.dumps({"currency":"USD cents exact rational strings","evidence":"SYNTHETIC_ONLY","actual_market_validation":"UNKNOWN",
 "scenarios":out,"nonmonetary_objectives":["access","welfare","continuity","sustainability","quality"],"synthetic_ordinal_options":obj,
 "unconstrained_pareto":pareto(obj),"governance_rejected":["paid_only"],"admissible_pareto":pareto({k:v for k,v in obj.items() if k!="paid_only"}),"caveats":"No measured demand, revenue, actual cost, conversion or taxes. No funding or transactions."},default=str,indent=2))
