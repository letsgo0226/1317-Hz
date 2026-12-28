"""ST19 finite synthetic arithmetic/countermodels, no network, no external money."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import json

def run():
    n_conserve=n_cycle=n_funded=n_positive=n_period=n_reserve=n_info=0
    # Signed accounts: conservation algebra; no funding assumption here.
    for p,r,a in product(range(-4,5),repeat=3):
        assert (p-a)+(r+a)==p+r
        n_conserve+=1
    for p0,r0,p1,r1 in product(range(5),repeat=4):
        if p1+r1==p0+r0 and p1==p0:
            assert not r0<r1
            n_cycle+=1
    for p,a in product(range(15),repeat=2):
        if a<=p:
            assert p-a>=0
            if p==0: assert a==0
            n_funded+=1
    for b,i,c in product(range(-4,9),range(9),range(9)):
        if c<i:
            assert b<b+i-c
            n_positive+=1
    for b0,a,n in product(range(7),range(1,8),range(13)):
        balances=[b0]
        for _ in range(n):balances.append(balances[-1]+a)
        assert balances[-1]==b0+n*a
        n_period+=1
    for reserve,a,n in product(range(25),range(1,10),range(25)):
        if n*a<=reserve:
            assert n<=reserve
            n_reserve+=1
    for info,receipt,a in product((False,True),(False,True),range(21)):
        credit=a if receipt else 0
        if info and not receipt:assert credit==0
        n_info+=1
    # Stronger finite check for boundary: for each cap, witness n=cap+1.
    for b0,a,cap in product(range(6),range(1,9),range(21)):
        assert b0+(cap+1)*a>cap
    # Generating function on positive constant periodic flow: geometric weighting.
    # Finite sums converge toward a regularized snapshot, not money.
    r=Fraction(1,2); a=7; terms=32
    weighted=sum(a*r**k for k in range(terms))
    assert weighted==a*(1-r**terms)/(1-r)
    # Abel-style normalized weighted constant series produces a, not cumulative n*a.
    normalized=(1-r)*weighted
    assert normalized==a*(1-r**terms)
    assert normalized<a and a/(1-r)==14
    # Explicit no-income world with identical perfect information.
    # Two worlds can share all known facts but differ in independently settled receipts.
    worlds=[
      {'world':'A','information_fingerprint':'same','authorized_receipt':False,'receipt':0,'cost':2,'net':-2},
      {'world':'B','information_fingerprint':'same','authorized_receipt':True,'receipt':9,'cost':2,'net':7},
    ]
    # Only funded transfer from reserve preserves aggregate value.
    reserve,receiver=5,0
    flow=[]
    for n in range(8):
        if reserve>=1:reserve-=1;receiver+=1
        flow.append({'step':n+1,'reserve':reserve,'receiver':receiver,'aggregate':reserve+receiver})
        assert reserve+receiver==5
    return {'scope':'SYNTHETIC_ONLY mathematical models, NOT live payment or forecast',
            'checks':{'closed_conservation':n_conserve,'closed_return_cycle':n_cycle,
                      'funded_transfer':n_funded,'positive_net_growth':n_positive,
                      'periodic_finite_prefix':n_period,'finite_reserve':n_reserve,
                      'information_receipt_truth_table':n_info,'finite_cap_witness':6*8*21},
            'countermodels':{
                'information_same_settlement_differs':worlds,
                'finite_reserve_flow':flow,
                'zero_resources_no_revenue':{'initial':0,'independent_settlement':0,'payable':0},
                'closed_cycle':{'payer0':5,'receiver0':0,'transfer':2,'reverse':2,'payer1':5,'receiver1':0},
                'positive_gross_negative_net':{'income':4,'all_modeled_cost':5,'net':-1}
            },
            'weighted_example':{'r':'1/2','a':a,'terms':terms,'weighted_finite':str(weighted),
                                'normalized_finite':str(normalized),'geometric_limit':'14',
                                'normalized_limit':'7','unweighted_partial_sum':terms*a,
                                'financial_settlement_evidence':False}
           }
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
