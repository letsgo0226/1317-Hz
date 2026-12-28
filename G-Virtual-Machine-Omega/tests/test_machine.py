import json, sqlite3, tempfile, unittest
from pathlib import Path
from gvm.core import PIN,core_bytes,quine,invoke,mark,encode,decode_text,feedback
from gvm.machine import Lab,MAX_STEPS,MAX_MACHINES
from gvm.ledger import Ledger
from gvm.mock_payment import MockPaymentAPI
from gvm.safety import Candidate,rank,POLICY
from gvm.evolution import evaluate
from gvm.sandbox_contract import capabilities,external_request
from gvm.upstream.anamnesis import infer,archive,restore,mask_step,g_mask_step
def tx(i='T1',a=3,source='sim:record'):
    return {'op':'transfer','txid':i,'payer':'A','payee':'B','amount':a,'source':source}
class VMTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'vm.sqlite'
        self.l=Lab(self.path);self.addCleanup(self.l.close)
        self.l.create('U0',{'A':20,'B':0})
    def test_core(self):
        self.assertEqual(len(core_bytes()),1317)
        self.assertEqual(quine(8),core_bytes())
        self.assertEqual(mark(3,1),9)
        self.assertEqual(decode_text(encode('回憶🌌'.encode())),'回憶🌌')
    def test_mutation_refused(self):
        with self.assertRaises(ValueError):invoke(core_bytes().replace(b'p*p',b'p+p'),'quine')
    def test_budget_generation(self):
        with self.assertRaises(ValueError):quine(65)
    def test_create_persistent(self):
        self.l.apply('U0',[{'op':'write','key':'x','value':'宇宙'}])
        v=self.l.view('U0')
        with Lab(self.path) as reopened:self.assertEqual(reopened.view('U0'),v)
    def test_independent_memory_file(self):
        self.l.create('U1',{'A':20,'B':0})
        self.l.apply('U0',[{'op':'write','key':'x','value':'one'},{'op':'file','key':'f.txt','value':'data'}])
        self.assertEqual(self.l.view('U1')['state']['memory'],{})
        self.assertEqual(self.l.view('U1')['state']['files'],{})
        c=self.l.view('U0');c['state']['memory']['x']='oops'
        self.assertEqual(self.l.view('U0')['state']['memory']['x'],'one')
    def test_traversal_denied(self):
        with self.assertRaises(ValueError):self.l.apply('U0',[{'op':'file','key':'../secret','value':'no'}])
    def test_snapshot_restore_budget(self):
        s=self.l.snapshot('U0');before=self.l.view('U0')
        self.l.apply('U0',[{'op':'tick','delta':3},tx()])
        result=self.l.restore('U0',s)
        self.assertEqual(result['state'],before['state'])
        self.assertLess(result['remaining'],before['remaining'])
    def test_fork_budget_split(self):
        sid=self.l.snapshot('U0');b=self.l.view('U0')['remaining'];c=self.l.fork('U0',sid,'U1')
        self.assertEqual(self.l.view('U0')['remaining']+c['remaining'],b-1)
        self.assertEqual(c['state'],self.l.view('U0')['state'])
    def test_fork_alternatives_never_sum(self):
        sid=self.l.snapshot('U0');self.l.fork('U0',sid,'U1')
        self.l.apply('U0',[tx()]);self.l.apply('U1',[tx()])
        self.assertEqual(self.l.compare('U0','U1')['aggregate_value'],None)
        merged=self.l.merge('U0','U1')
        self.assertEqual(merged['state']['ledger']['balances'],{'A':17,'B':3})
    def test_divergence_conflict(self):
        s=self.l.snapshot('U0');self.l.fork('U0',s,'U1');self.l.apply('U1',[tx()])
        before=self.l.view('U0')
        with self.assertRaises(ValueError):self.l.merge('U0','U1')
        self.assertEqual(self.l.view('U0'),before)
    def test_cross_owner_restore_denied(self):
        sid=self.l.snapshot('U0');self.l.create('U1',{'A':20,'B':0})
        with self.assertRaises(KeyError):self.l.restore('U1',sid)
    def test_duplicate_replay_credit(self):
        sid=self.l.snapshot('U0')
        self.l.apply('U0',[tx(),tx()])
        self.assertEqual(self.l.view('U0')['state']['ledger']['balances']['B'],3)
        after=self.l.view('U0')['state']['ledger']
        self.l.restore('U0',sid);self.l.apply('U0',[tx()])
        self.assertEqual(self.l.view('U0')['state']['ledger'],after)
    def test_replay_matches(self):
        sid=self.l.snapshot('U0');es=[{'op':'mark','key':'m','p':4,'k':1},tx()]
        self.l.fast_forward('U0',es);v=self.l.replay_from('U0',sid,es)
        self.assertTrue(v['same_as_now']);self.assertFalse(v['committed'])
        self.assertEqual(v['settled_revenue'],0)
    def test_atomic_rollback(self):
        v=self.l.view('U0')
        with self.assertRaises(ValueError):self.l.apply('U0',[tx(),tx('T2',50,'sim:other')])
        self.assertEqual(self.l.view('U0'),v)
    def test_insufficient_zero(self):
        self.l.create('U1',{'A':0,'B':0})
        with self.assertRaises(ValueError):self.l.apply('U1',[tx()])
    def test_refund(self):
        a=tx();a.update(kind='PAYMENT',parent=None)
        b={'op':'transfer','txid':'r','payer':'B','payee':'A','amount':3,'source':'sim:refund','kind':'REFUND','parent':'T1'}
        self.l.apply('U0',[a,b,b])
        self.assertEqual(self.l.view('U0')['state']['ledger']['balances'],{'A':20,'B':0})
    def test_mock_payment_bridge(self):
        l=Ledger.from_dict(self.l.view('U0')['state']['ledger'])
        # A mock instance provides synthetic event evidence. Only replay its
        # already-validated ledger events into the persistent VM.
        api=MockPaymentAPI(l)
        api.order('fixture:buyer','req1','o','A','B',3)
        # Match actual API capture signature (separate offline approval role).
        api.capture('fixture:merchant','req2','o')
        for e in l.events:self.l.apply('U0',[dict(e,op='transfer')])
        self.assertEqual(l.to_dict(),self.l.view('U0')['state']['ledger'])
    def test_unauthorized_invariance(self):
        v=self.l.view('U0')
        for fn in (lambda:self.l.apply('U0',[tx()],False),lambda:self.l.snapshot('U0',False),lambda:self.l.stop('U0',False)):
            with self.assertRaises(PermissionError):fn()
        self.assertEqual(self.l.view('U0'),v)
    def test_stop_monotonic(self):
        sid=self.l.snapshot('U0');v=self.l.stop('U0')
        self.assertTrue(v['stopped']);self.assertEqual(self.l.stop('U0'),v)
        for fn in (lambda:self.l.restore('U0',sid),lambda:self.l.recover('U0',sid),lambda:self.l.fork('U0',sid,'U1'),lambda:self.l.apply('U0',[tx()])):
            with self.assertRaises(PermissionError):fn()
    def test_recover_from_corruption(self):
        sid=self.l.snapshot('U0');old=self.l.view('U0')['state']
        self.l.apply('U0',[tx()])
        self.l.db.execute("UPDATE vm SET state=? WHERE id='U0'",(b'bad',))
        with self.assertRaises(ValueError):self.l.view('U0')
        self.assertEqual(self.l.recover('U0',sid)['state'],old)
    def test_stop_corrupt_state(self):
        self.l.db.execute("UPDATE vm SET state=? WHERE id='U0'",(b'bad',))
        self.assertTrue(self.l.stop('U0')['stopped'])
        self.assertEqual(self.l.db.execute("SELECT stopped FROM vm WHERE id='U0'").fetchone()[0],1)
    def test_snapshot_corruption_refused(self):
        sid=self.l.snapshot('U0');v=self.l.view('U0')
        self.l.db.execute('UPDATE snapshot SET state=? WHERE owner=? AND sid=?',(b'bad','U0',sid))
        with self.assertRaises(ValueError):self.l.restore('U0',sid)
        self.assertEqual(self.l.view('U0'),v)
    def test_time_bounds(self):
        with self.assertRaises(ValueError):self.l.apply('U0',[{'op':'tick','delta':-1}])
    def test_machine_cap(self):
        for i in range(1,MAX_MACHINES):self.l.create('U'+str(i),{'A':0})
        with self.assertRaises(ValueError):self.l.create('U8',{'A':0})
    def test_state_bounds(self):
        with self.assertRaises(ValueError):self.l.apply('U0',[{'op':'write','key':'k','value':'x'*4097}])
    def test_disallow_live(self):
        with self.assertRaises(ValueError):self.l.apply('U0',[{'op':'network','url':'example.com'}])
        self.assertFalse(capabilities()['sandbox_connected'])
        with self.assertRaises(PermissionError):external_request('capture')
        self.assertFalse(POLICY['REAL_TRADING'])
    def test_anamnesis_upstream(self):
        k={'schema':1,'facts':[{'atom':'P','source':'fixture'}],
           'rules':[{'id':'r1','if':['P'],'then':'Q','source':'fixture'}]}
        ev=infer(k);self.assertIn('Q',ev['derived'])
        a=archive(k);self.assertEqual(restore(a,a['sha256']),k)
        for x in range(16):self.assertEqual(g_mask_step(x,(1,2)),mask_step(x,(1,2)))
    def test_feedback_no_settlement(self):
        for a in (False,True):
            for b in (False,True):self.assertEqual(feedback(a,b)['settled_revenue'],0)
        self.assertEqual(rank([Candidate('x',10,2,True,False,True)])[0]['action'],'NONE')
    def test_evolution_review_not_install(self):
        r=evaluate();self.assertEqual(r['candidates'],16);self.assertFalse(r['installed'])
        self.assertEqual(r['ambiguous_partial_candidates'],2)
    def test_restore_then_history_still_audited(self):
        sid=self.l.snapshot('U0');self.l.apply('U0',[tx()]);self.l.restore('U0',sid)
        ops=[r[0] for r in self.l.db.execute('SELECT op FROM audit ORDER BY seq')]
        self.assertEqual(ops,['CREATE','SNAPSHOT','APPLY','RESTORE'])

    def test_snapshot_cap(self):
        for i in range(64):
            self.l.snapshot('U0')
            if i!=63:self.l.apply('U0',[{'op':'tick','delta':1}])
        self.l.create('U1',{'A':0})
        with self.assertRaises(ValueError):self.l.snapshot('U1')
    def test_budget_exhaustion_no_reset(self):
        sid=self.l.snapshot('U0')
        for _ in range(127):self.l.snapshot('U0')
        self.assertEqual(self.l.view('U0')['remaining'],0)
        with self.assertRaises(PermissionError):self.l.restore('U0',sid)
        self.assertTrue(self.l.stop('U0')['stopped'])
    def test_two_process_reopen(self):
        import subprocess,sys
        self.l.apply('U0',[tx()])
        out=subprocess.check_output([sys.executable,'-B','-m','gvm.cli','--db',str(self.path),'view','U0'],timeout=5)
        self.assertEqual(json.loads(out)['state']['ledger']['balances']['B'],3)

    def test_bounded_virtual_schedule(self):
        self.l.schedule('U0',[{'at':5,'event':{'op':'write','key':'k','value':'last'}},
                              {'at':2,'event':{'op':'write','key':'k','value':'first'}},
                              {'at':2,'event':tx()}])
        state=self.l.view('U0')['state']
        self.assertEqual((state['time'],state['memory']['k'],state['ledger']['balances']['B']),(5,'last',3))
        self.assertEqual(self.l.db.execute('SELECT op FROM audit ORDER BY seq DESC LIMIT 1').fetchone()[0],'FINITE_SCHEDULE')
    def test_schedule_stale_atomic(self):
        self.l.apply('U0',[{'op':'tick','delta':1}])
        v=self.l.view('U0')
        for t in (0,1002):
            with self.assertRaises(ValueError):self.l.schedule('U0',[{'at':t,'event':tx()}])
        self.assertEqual(v,self.l.view('U0'))
if __name__=='__main__':unittest.main()


