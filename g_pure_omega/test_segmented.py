import unittest
from pathlib import Path
from segmented import State,advance,native,HASH,span,MAX_INT
G=Path(__file__).resolve().parents[1]/"1317-Hz.sh"
if not G.exists():G=Path(__file__).resolve().parents[2]/"g-pure-v1"/"1317-Hz.sh"
def ref(s,rules,n):
    # independent reference, directly over exact integer coordinates.
    q,h=s.q,s.h;t=dict(s.tape)
    for _ in range(n):
        matches=[r for r in rules if (r[0],r[1])==(q,t.get(h,0))]
        if not matches:break
        _,_,q,b,d=matches[0];t[h]=b;h+=d
    halt=not any((r[0],r[1])==(q,t.get(h,0)) for r in rules)
    return State(q,h,tuple(sorted(t.items()))),halt
class Tests(unittest.TestCase):
    def test_direct_and_reference(self):
        for h in (-3,0,4):
            for data in ([],[0],[1,0,2]):
                for d in (-1,0,1):
                    rules=[[0,i,0,(i+1)%3,d] for i in range(3)]
                    initial=State(0,h,tuple(enumerate(data)))
                    actual=native(G,0,h,data,rules,6)
                    want,halt=ref(initial,rules,6)
                    self.assertEqual((want.q,want.h,[list(x) for x in want.tape],halt),tuple(actual))
                    p=advance(G,initial,rules,6,chunk=2)
                    self.assertEqual(p.state,want)
                    self.assertEqual(p.status,"STEP_LIMIT")
    def test_sparse_blank_and_negative(self):
        s=State(0,-2,((-4,0),(0,0),(3,1)))
        rules=[[0,0,0,0,1],[0,1,1,0,-1]]
        p=advance(G,s,rules,8,chunk=8)
        want,halt=ref(s,rules,8)
        self.assertEqual(p.state,want);self.assertEqual(p.status,"HALTED")
        self.assertIn((-2,0),p.state.tape);self.assertNotIn((-3,0),p.state.tape)
    def test_wide_checkpoint(self):
        s=State(0,5000,((0,0),))
        r=[[0,0,0,0,1]]
        p=advance(G,s,r,3,chunk=1)
        self.assertEqual(p.status,"UNSUPPORTED_WIDE_STATE")
        self.assertEqual(p.state,State(0,5001,((0,0),(5000,0))))
        again=advance(G,p.state,r,2)
        self.assertEqual(again.state,p.state);self.assertEqual(again.calls,0)
    def test_chunk_halt_zero(self):
        s=State(0,0,())
        self.assertEqual(advance(G,s,[],0).status,"HALTED")
        self.assertEqual(advance(G,s,[[0,0,0,0,1]],0).status,"STEP_LIMIT")
        p=advance(G,s,[[0,0,1,1,1]],10)
        self.assertEqual(p.status,"HALTED");self.assertEqual(p.state,State(1,1,((0,1),)))
        self.assertIsNone(p.exact_executed_steps)
    def test_call_limit(self):
        s=State(0,0,());r=[[0,0,0,0,1]]
        p=advance(G,s,r,7,chunk=2,call_limit=2)
        self.assertEqual(p.status,"CALL_LIMIT")
        self.assertEqual(p.state,ref(s,r,4)[0])
    def test_coordinate_bound(self):
        s=State(0,MAX_INT,())
        p=advance(G,s,[[0,0,0,0,1]],1)
        self.assertEqual(p.status,"COORDINATE_BOUND");self.assertEqual(p.state,s);self.assertEqual(p.calls,0)
    def test_malformed(self):
        for bad in [((0,0),(0,1)),((1,0),(0,0)),((0,True),)]:
            with self.assertRaises(ValueError):State(0,0,bad)
        s=State(0,0,())
        for r in [[[0,0,0,0,2]],[[0,0,0,0,1]]*2,[[True,0,0,0,0]]]:
            with self.assertRaises(ValueError):advance(G,s,r,1)
        for n in [-1,True,1000001]:
            with self.assertRaises(ValueError):advance(G,s,[],n)
if __name__=="__main__":unittest.main()
