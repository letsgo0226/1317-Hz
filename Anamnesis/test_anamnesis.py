import itertools,json,sys,subprocess,unittest,random,hashlib
from pathlib import Path
import anamnesis as a
ROOT=Path(__file__).parent
K=json.loads((ROOT/'fixture.json').read_text())
def kb(mask,rules):
    return {'schema':1,'facts':[{'atom':f'A{i}','source':'fixture'} for i in range(4) if mask>>i&1],
        'rules':[{'id':f'R{j}','if':[f'A{i}' for i in range(4) if u>>i&1],'then':f'A{v.bit_length()-1}','source':'fixture'} for j,(u,v) in enumerate(rules)]}
class Tests(unittest.TestCase):
    def test_core(self):
        o=json.loads(subprocess.check_output(['sh',str(ROOT/'G-AI-Anamnesis-Omega.sh'),'verify-core']))
        self.assertEqual(o['sha256'],a.SHA)
    def test_codec(self):
        for n in range(5):
            for p in itertools.product((0,1,127,255),repeat=n):self.assertEqual(a.dec(a.enc(bytes(p))),bytes(p))
    def test_archive_cli(self):
        p=['sh',str(ROOT/'G-AI-Anamnesis-Omega.sh')]
        ar=json.loads(subprocess.check_output(p+['archive'],input=a.canonical(K)))
        self.assertEqual(json.loads(subprocess.check_output(p+['restore',ar['sha256']],input=a.canonical(ar))),K)
        self.assertEqual(a.restore(ar,ar['sha256']),K)
        self.assertEqual(a.restore(a.archive(K,ar['sha256']),a.archive(K,ar['sha256'])['sha256']),K)
    def test_tamper(self):
        ar=a.archive(K)
        for bad in [dict(ar,sha256='0'*64),dict(ar,code=ar['code'][:-2]+'00'),a.archive(kb(0,[]))]:
            with self.assertRaises(ValueError):a.restore(bad,ar['sha256'])
    def test_cycle_unknown(self):
        self.assertEqual(a.infer(kb(0,[(1,2),(2,1)]))['derived'],[])
        self.assertEqual(a.infer(kb(1,[(1,2),(2,1)]))['derived'],['A0','A1'])
        self.assertNotIn('Z',a.infer(K)['derived'])
    def test_invalid_injection(self):
        for v in ['{"schema":1,"schema":1,"facts":[],"rules":[]}', '{"schema":NaN,"facts":[],"rules":[]}']:
            with self.assertRaises(ValueError):a.strict_json(v.encode())
        for obj in [dict(K,command='rm -rf /'),dict(K,schema=True),dict(K,facts=[{'atom':'$(id)','source':'x'}]),dict(K,rules=[{'id':'r','if':[],'then':'x','source':'x'}])]:
            with self.assertRaises(ValueError):a.infer(obj)
    def test_provenance(self):
        x=a.infer(K);self.assertEqual(x['derived'],list('ABCD')); self.assertEqual(x['proof']['C']['premises'],['A','B'])
        self.assertEqual(len(a.common(K,K)),3)
        altered=json.loads(json.dumps(K));altered['rules'][0]['then']='E';self.assertEqual(len(a.common(K,altered)),2)
    def test_dirichlet(self):
        for n in range(1,6):
            for c in itertools.product((-2,0,3),repeat=n):self.assertEqual(a.invert(a.samples(list(c))),list(c))
    def test_js(self):
        cases=[kb(m,[(u,v)]) for m in range(16) for u in range(1,16) for v in (1,2,4,8)]
        rng=random.Random(1317)
        cases += [kb(rng.randrange(16),[(rng.randrange(1,16),1<<rng.randrange(4)) for _ in range(6)]) for _ in range(256)]
        expected=[a.infer(x)['derived'] for x in cases]
        actual=json.loads(subprocess.check_output(['node',str(ROOT/'independent.js')],input=a.canonical({'mode':'infer','cases':cases})))
        self.assertEqual(expected,actual)
        ar=a.archive(K);test={'mode':'restore','archive':ar,'digest':ar['sha256']}
        self.assertEqual(json.loads(subprocess.check_output(['node',str(ROOT/'independent.js')],input=a.canonical(test))),list('ABCD'))
        print('independent JS comparisons',len(cases), flush=True)
    def test_g_finite(self):
        for m in range(16):
            for r in [(1,2),(3,4),(4,8),(8,1)]:
                self.assertEqual(a.g_mask_step(m,r),a.mask_step(m,r))
        print('actual G rule-step comparisons 64',flush=True)
    def test_order_fixedpoint(self):
        rules=[(1,2),(2,4),(4,8),(8,1)]
        for m in range(16):
            target=None
            for order in itertools.permutations(rules):
                x=m
                for n in range(5):
                    p=x
                    for r in order:x=a.mask_step(x,r)
                    self.assertEqual(x&p,p)
                    if x==p:break
                else:self.fail('no stabilization')
                if target is None:target=x
                self.assertEqual(x,target)
        self.assertEqual([0,2,1][1],2);self.assertEqual([0,2,1][2],1)
        print('fair fixed-rule sweep comparisons 384',flush=True)
if __name__=='__main__':unittest.main(verbosity=2)
