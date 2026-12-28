"""A–J six-slot wheel experiments, exact synthetic integer arithmetic only."""
from .ledger import Ledger,Rejected,digest
from random import Random
from itertools import product
U=[f'U{i}' for i in range(6)]
def open6(n):return Ledger({u:n for u in U})
def try_x(l,i,p,q,a,kind='TRANSFER'):
    try:l.transfer('t'+str(i),p,q,a,'sim:fixture-t'+str(i),kind);return True
    except Rejected:return False
def row(l,**other):return dict(scope='SYNTHETIC_ONLY',balances=l.balances,total=l.total,transactions=len(l.events),real_settlement=False,**other)
def experiments():
    out={}
    l=open6(100)
    for i in range(6):assert try_x(l,i,U[i],U[(i+1)%6],10)
    assert l.balances=={u:100 for u in U}
    out['A']=row(l,description='equal circular transfer; every slot returns')
    l=open6(20)
    for i in range(1,6):assert try_x(l,i,U[i],'U0',20)
    assert all(not try_x(l,10+i,U[i],'U0',1) for i in range(1,6))
    out['B']=row(l,description='fixed U0 recipient, rotating payers; depletion blocks continuation')
    l=open6(50);accepted=[];rejected=[]
    for i in range(1,31):
        (accepted if try_x(l,i,U[1+(i-1)%5],'U0',i) else rejected).append(i)
    out['C']=row(l,description='increasing sequence with finite payer reserves',accepted=accepted,rejected=rejected)
    # Every finite prefix n has independent modeled initial reserve 5*T_n; these
    # are DIFFERENT openings. No finite account is inferred to support infinite growth.
    prefixes=[]
    for n in (1,2,4,8,16,32):
        reserve=n*(n+1)//2;l=Ledger({'U0':0,**{u:reserve for u in U[1:]}})
        for i in range(1,n+1):assert try_x(l,i,U[1+(i-1)%5],'U0',i)
        prefixes.append(row(l,n=n,explicit_funded_opening_total=5*reserve,recipient=reserve))
    out['D']={'scope':'SYNTHETIC_ONLY','description':'finite approximations with distinct explicit reserve per prefix, not an infinite funded stream','prefixes':prefixes,'real_settlement':False}
    l=open6(12);successful=0
    for i in range(1,26):
        successful+=try_x(l,i,U[1+(i-1)%5],'U0',3)
    assert successful==20 and l.balances['U0']==72
    out['E']=row(l,description='periodic fixed positive shifts terminate when finite reserve exhausted',successful=successful)
    # Model an explicit, funded counterparty; payment transfers their existing
    # fixture balance for an assumed service, not a claim of produced economic value.
    l=Ledger({**{u:0 for u in U},'external_fixture_payer':60})
    assert try_x(l,1,'external_fixture_payer','U0',15,'PRODUCTION')
    out['F']=row(l,description='assumed production payment from explicit fixture payer, not actual revenue',assumed_service_payment=15)
    l=open6(0);assert not try_x(l,1,'U1','U0',1)
    out['G']=row(l,description='zero initial funds and no externally funded counterparties')
    # Equal complete finite probability: two possible future choices; observation
    # uncertainty H=1 bit, no independent receipt or debit event in either branch.
    base=open6(0);h=base.to_dict()
    a=Ledger.from_dict(h);b=Ledger.from_dict(h)
    out['H']=row(base,description='two equiprobable possible future records (Shannon entropy 1 bit); no finance event',
                 entropy_bits=1,branches=[digest({'ledger':a.to_dict(),'future':'x'}),digest({'ledger':b.to_dict(),'future':'y'})],
                 merged_total=Ledger.merge(a.to_dict(),b.to_dict()).total)
    # Random temporal branch exploration uses reproducible seed, each branch
    # is a possible state, not additional assets. Divergent branch merge rejected.
    l=open6(9);a=Ledger.from_dict(l.to_dict());b=Ledger.from_dict(l.to_dict());rng=Random(1317)
    p,q=rng.sample(U,2);assert try_x(a,1,p,q,1);assert try_x(b,1,q,p,1)
    try:Ledger.merge(a.to_dict(),b.to_dict());raise AssertionError('unexpected merge')
    except Rejected:pass
    out['I']={'scope':'SYNTHETIC_ONLY','description':'seeded divergent future branches; reject merge, never sum assets','seed':1317,
              'one_total':a.total,'other_total':b.total,'sum_not_authorized':a.total+b.total,'merge':'REJECTED_DIVERGENT','real_settlement':False}
    # Each case owns a separate synthetic counterparty budget; cost paid to
    # expense counterparty; aggregate always fixed and net not guaranteed.
    cases=[]
    for amount,cost in ((6,2),(3,5),(4,4)):
        l=Ledger({**{u:10 if u=='U0' else 0 for u in U},'fixture_customer':6,'fixture_supplier':0})
        assert try_x(l,1,'fixture_customer','U0',amount,'PRODUCTION')
        assert try_x(l,2,'U0','fixture_supplier',cost)
        cases.append(row(l,receipt=amount,cost=cost,conditional_net=amount-cost))
    reserve=Ledger({'U0':0,**{u:3 for u in U[1:]}})
    accepted=0
    for i in range(1,21):accepted+=try_x(reserve,i,U[1+(i-1)%5],'U0',1)
    assert accepted==15
    out['J']={'scope':'SYNTHETIC_ONLY','description':'positive/negative/zero net and finite reserve exhaustion','cases':cases,'exhaustion':row(reserve,accepted=accepted),'real_settlement':False}
    return out
if __name__=='__main__':
    import json
    print(json.dumps(experiments(),indent=2,sort_keys=True))
