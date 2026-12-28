"""Independent synthetic witness; no live finance, network or physical time."""
from simulator import Timeline, PIN, Rejected
import json
def run():
    t=Timeline({'payer':7,'recipient':0,'supplier':1},budget=40)
    s=t.snapshot('root',authorized=True)
    t.move('root',-3,authorized=True)
    past=t.view()['state']['time']
    t.move('root',7,authorized=True);future=t.view()['state']['time']
    t.restore('root',s,authorized=True);restored=t.view()['state']['time']
    t.fork('root',s,'alternate',authorized=True)
    e=dict(txid='t1',payer='payer',payee='recipient',amount=3,source='sim:t1')
    t.transfer('root',authorized=True,**e)
    before=t.view()['state']['ledger']['balances']
    dup=t.transfer('root',authorized=True,**e)
    assert before==t.view()['state']['ledger']['balances']
    try:t.merge('root','alternate',authorized=True);raise AssertionError('divergent merge')
    except Rejected:pass
    # Even after restore, re-executing same hypothetical event cannot aggregate holdings.
    t.restore('root',s,authorized=True)
    t.transfer('root',authorized=True,**e)
    assert t.view()['state']['ledger']['balances']==before
    jobs=[{'id':'j'+str(i),'op':'mark','p':i+2,'k':i%3} for i in range(8)]
    jobs += [{'id':'q','op':'quine','n':2},{'id':'o','op':'omega'}]
    answers=t.schedule(jobs,authorized=True,workers=2)
    rem=t.remaining;assert t.schedule(jobs,authorized=True,workers=2)==answers and t.remaining==rem
    # A failed or hypothetical task is not a credit.
    assert t.view()['state']['ledger']['balances']==before
    # Three independent finite hypotheses: zero, closed, net-negative.
    zero=Timeline({'payer':0,'recipient':0},budget=3)
    try:zero.transfer('root',authorized=True,txid='z',payer='payer',payee='recipient',amount=1,source='sim:z');raise AssertionError('zero input')
    except Rejected:pass
    negative=Timeline({'buyer':4,'seller':5,'supplier':0},budget=3)
    negative.transfer('root',authorized=True,txid='sale',payer='buyer',payee='seller',amount=4,source='sim:sale',kind='PRODUCTION')
    negative.transfer('root',authorized=True,txid='cost',payer='seller',payee='supplier',amount=5,source='sim:cost')
    t.stop(authorized=True)
    try:t.move('root',1,authorized=True);raise AssertionError('stopped')
    except PermissionError:pass
    return {'scope':'SYNTHETIC_ONLY; signed indices not physical times; no real revenue',
            'labels':{'past':past,'future':future,'restored':restored},
            'duplicate_transfer':dup,'root_ledger':before,'alternate_ledger':t.view('alternate')['state']['ledger']['balances'],
            'aggregate_of_branches':None,'merge_divergent':'REJECTED',
            'initial_budget':t.initial,'spent':t.spent,'remaining':t.remaining,
            'compute':{'jobs':[{k:v for k,v in r.items() if k!='pid'} for r in answers],
                       'distinct_local_worker_pids':len(set(r['pid'] for r in answers)),
                       'replay_no_extra_charge':True,'network':False,'core':PIN},
            'counterexamples':{'zero_input':zero.view()['state']['ledger']['balances'],
                               'negative_net':4-5,'negative_net_balances':negative.view()['state']['ledger']['balances'],
                               'closed_total':sum(before.values()),'settled_revenue':0},
            'stopped':t.stopped}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
