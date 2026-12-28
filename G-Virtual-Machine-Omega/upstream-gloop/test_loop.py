import unittest
from loop import *

def fixture(i,account='DEMO',amount='3.00',currency='USD'):
    return dict(account_id=account,as_of_time=f'2026-01-0{i}T00:00:00Z',
        balances=[dict(currency=currency,available_balance=dict(currency_code=currency,value=amount))])

class Tests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(report([0]*17)[-1],(16,0,0,0))
    def test_demo(self):
        vals=list(ledger(json.loads((ROOT/'demo.json').read_text())))
        self.assertEqual(vals,[270,270,170,170,440])
        self.assertEqual([x[-1] for x in report([0]+vals)],[0,0,1,1,0])
    def test_tamper(self):
        self.assertRaises(ValueError,execute,G+b' ','quine')
    def test_duplicate(self):
        self.assertRaises(ValueError,list,ledger([[['a','receipt',10],['a','receipt',12]]]))
    def test_negative(self):
        self.assertRaises(ValueError,list,ledger([[['a','fee',-1]]]))
    def test_snapshot(self):
        self.assertEqual(list(snapshots([fixture(1),fixture(1),fixture(2,amount='2.90')])),[300,290])
    def test_mixed(self):
        self.assertRaises(ValueError,list,snapshots([fixture(1),fixture(2,'other')]))
    def test_order(self):
        self.assertRaises(ValueError,list,snapshots([fixture(2),fixture(1)]))
    def test_precision(self):
        self.assertRaises(ValueError,list,snapshots([fixture(1,amount='1.001')]))
    def test_currency(self):
        self.assertRaises(ValueError,list,snapshots([fixture(1,currency='EUR')]))
    def test_conflict(self):
        self.assertRaises(ValueError,list,snapshots([fixture(1),fixture(1,amount='9')]))
if __name__=='__main__':
    unittest.main()
