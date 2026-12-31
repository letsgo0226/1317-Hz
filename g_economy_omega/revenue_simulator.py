"""No live billing or market inference. Exact rational assumptions only."""
from fractions import Fraction as F
from cost_model import Cost,nonnegative
from math import ceil
def rate(x):
    x=nonnegative(x)
    if x>1:raise ValueError("rate")
    return x
def simulate(cost,free,paid,price,fee_rate,fixed_fee,refund_rate,reserve_rate,withdrawal=0):
    price,fixed_fee,withdrawal=map(nonnegative,(price,fixed_fee,withdrawal))
    fee_rate,refund_rate,reserve_rate=map(rate,(fee_rate,refund_rate,reserve_rate))
    gross=paid*price
    refund=gross*refund_rate
    fees=gross*fee_rate+paid*fixed_fee   # fees retained on refunded orders assumed
    reserve=gross*reserve_rate # synthetic risk/tax buffer; not tax calculation
    variable_and_fixed=cost.cost(free,paid)
    base=cost.fixed_total()+free*cost.free_unit()+withdrawal
    contribution=price*(1-refund_rate-fee_rate-reserve_rate)-fixed_fee-cost.paid_unit()
    net=gross-refund-fees-reserve-variable_and_fixed-withdrawal
    break_even=(0 if base==0 else ceil(base/contribution)) if contribution>0 else (0 if base==0 else None)
    assert net==paid*contribution-base
    return {"evidence":"SYNTHETIC_ONLY","market_validation":"UNKNOWN","gross":gross,"refunds_expected":refund,
        "fees_assumed":fees,"reserve_assumed":reserve,"operating_cost":variable_and_fixed,
        "withdrawal_assumed":withdrawal,"net_after_reserve":net,"net_per_paid_unit":contribution,
        "break_even_paid_units":break_even,"unit_cost_all":variable_and_fixed/(free+paid) if free+paid else None,
        "actual_settled_revenue":None}
def pareto(options):
    """All five nonmonetary ordinal welfare objectives maximize, no conversion to cash."""
    if type(options)!=dict or len(options)>64:raise ValueError("finite options")
    if any(type(k)!=str or type(v)!=tuple or len(v)!=5 or any(type(x)!=int or not 0<=x<=3 for x in v) for k,v in options.items()):raise ValueError("synthetic objective")
    return sorted(k for k,v in options.items() if not any(
        all(a>=b for a,b in zip(w,v)) and any(a>b for a,b in zip(w,v)) for w in options.values()))
