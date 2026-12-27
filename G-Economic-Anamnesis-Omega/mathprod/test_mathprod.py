import itertools, unittest, tempfile, json
from pathlib import Path
from fractions import Fraction as F
import mathematics as m
import production as p

class MathTest(unittest.TestCase):
    def test_prefix_roundtrip_exhaustive(self):
        cases=0
        for n in range(5):
            for v in itertools.product(range(-2,3),repeat=n):
                self.assertEqual(m.difference(m.prefix(v)),v);cases+=1
        self.assertEqual(cases,781)
    def test_abel_identity_exhaustive(self):
        a=list(itertools.product(range(-1,2),repeat=3))
        for v,w in itertools.product(a,repeat=2):self.assertEqual(*m.abel_summation(v,w))
    def test_interpolation_exhaustive(self):
        for n in range(1,5):
            for v in itertools.product(range(-2,3),repeat=n):
                pts=[(x,m.poly_at(v,x)) for x in range(n)]
                self.assertEqual(m.reconstruct_polynomial(pts),v)
    def test_interpolation_non_unique_without_degree(self):
        xs=[0,1,2]
        a=(0,0,0,0);b=(0,2,-3,1)
        self.assertNotEqual(a,b)
        self.assertEqual([m.poly_at(a,x) for x in xs],[m.poly_at(b,x) for x in xs])
        with self.assertRaises(ValueError):m.reconstruct_polynomial([(1,0),(1,1)])
    def test_abel_regularization(self):
        for n in range(1,1001):
            r=F(n-1,n);err,bnd=m.regularization_error(r)
            self.assertLessEqual(err,bnd);self.assertEqual(m.divergent_positive(r),n)
        self.assertEqual(m.abel_alt(F(999,1000)),F(1000,1999))
        partial=[sum((-1)**k for k in range(n)) for n in range(1,101)]
        self.assertEqual(partial[::2],[1]*50)
        self.assertEqual(partial[1::2],[0]*50) # In general, parity determines subsequence limit.
    def test_projection_unitary_selfadjoint(self):
        for x,y in itertools.product(range(-10,11),repeat=2):
            v=(F(x),F(y));self.assertEqual(m.unrotate(m.rotate(v)),v)
            self.assertEqual(m.squared_norm(m.rotate(v)),m.squared_norm(v))
            self.assertEqual(m.dot(m.self_adjoint_a(v),(F(2),F(-1))),m.dot(v,m.self_adjoint_a((F(2),F(-1)))))
        self.assertEqual(m.project((0,7)),(0,0))
        self.assertNotEqual(m.squared_norm((0,7)),0)
    def test_prior_affine_and_residue(self):
        for b,r in itertools.product(range(-5,6),repeat=2):
            for n in range(1,21):
                z=F(n-1,n)
                self.assertEqual(m.rate_recovery(b,r,z), F(b)*(1-z)+F(r)*z)
                self.assertLessEqual(abs(m.rate_recovery(b,r,z)-r),abs(F(b-r))*(1-z))
        for c in (-7,0,9):
            for n in range(1,101):
                z=F(n-1,n)
                self.assertEqual(m.normalized_residue(c,z),1+F(c,n))
        self.assertNotEqual(m.normalized_residue(-7,F(1,2)),m.normalized_residue(9,F(1,2)))
        self.assertEqual(m.spectral_diagonal((2,3),(1,0)),(2,0))
        self.assertEqual(m.spectral_diagonal((2,3),(0,1)),(0,3))
    def test_stirling_entropy(self):
        self.assertGreater(m.stirling_log_error(5),m.stirling_log_error(50))
        self.assertAlmostEqual(m.entropy([F(1,2),F(1,2)]),1.0)
        self.assertAlmostEqual(m.entropy([1,0]),0.0)

class ProductionTest(unittest.TestCase):
    def test_roundtrip(self):
        for body in ['', 'comma,', 'quote"', 'line\nbreak', '漢字🙂', 'tab\t', ' leading ', 'nan']:
            rows=[{'id':'1','title':'title','body':body}]
            self.assertEqual(p.from_csv(p.to_csv(rows)),rows)
    def test_fail_closed(self):
        for x in [[{'id':'1','title':'title','body':1}],[{'id':'1','title':'title','body':'x'}]*2,[{'id':'1','title':'title','body':'x','extra':'x'}]]:
            with self.assertRaises(ValueError):p.canonical(x)
        with self.assertRaises(ValueError):p.from_csv(b'id,body,title\na,b,c')
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'G';f.write_bytes(b'bad')
            with self.assertRaises(ValueError):p.verified_core(f)
    def test_actual_g_production(self):
        # Package root may hold the core one level higher after integration.
        root=Path(__file__).parent
        g=root/'1317-Hz.sh'
        if not g.exists():g=root.parent/'1317-Hz.sh'
        data,r=p.run(g,p.sample_records())
        self.assertEqual(r['input_sha256'],r['recovered_sha256'])
        self.assertEqual(r['actual_revenue'],'NONE_OBSERVED')
        self.assertEqual(p.from_csv(data),p.sample_records())
    def test_finance_state_distinction(self):
        self.assertEqual(p.hypothetical_net(1000,0,10)['net_cents'],-10)
        self.assertEqual(p.hypothetical_net(1000,1000,10)['net_cents'],990)
        with self.assertRaises(ValueError):p.hypothetical_net(1,0,-1)

if __name__=='__main__':unittest.main()
