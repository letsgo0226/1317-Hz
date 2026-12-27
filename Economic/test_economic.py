import unittest,copy,json,tempfile,pathlib,subprocess
from economic import *
class Payment(unittest.TestCase):
    def state(self):return Ledger(ORDERS)
    def assertBlocked(self,L,e):
        s=L.state(); before=copy.deepcopy(L.seen)
        with self.assertRaises(Blocked):L.event(e)
        self.assertEqual(s,L.state());self.assertEqual(before,L.seen)
    def test_exact_capture(self):
        for field,bad in (("amount",301),("currency","JPY"),("merchant","wrong"),("product","wrong"),("verified",False),("source","LIVE"),("dry_run",False),("amount",True),("fee",300)):
            L=self.state();self.assertBlocked(L,{**EVENTS[0],field:bad})
        L=self.state();L.event(EVENTS[0]);self.assertEqual(L.buckets["USD"]["pending"],250);self.assertEqual(L.buckets["USD"]["available"],0)
    def test_idempotency(self):
        L=self.state();L.event(EVENTS[0]);s=L.state()
        self.assertEqual(L.event(EVENTS[0]),"DUPLICATE");self.assertEqual(s,L.state())
        self.assertBlocked(L,{**EVENTS[0],"amount":301})
        self.assertBlocked(L,{**EVENTS[0],"event_id":"E99"})
    def test_order_and_fulfillment(self):
        L=self.state()
        self.assertBlocked(L,EVENTS[4]);self.assertBlocked(L,EVENTS[2])
        L.event(EVENTS[0]);self.assertBlocked(L,EVENTS[4])
        L.event(EVENTS[2]);L.event(EVENTS[4]);self.assertTrue(L.orders["ORDER1"]["fulfilled"])
        self.assertBlocked(L,{**EVENTS[4],"event_id":"E99"})
    def test_withdrawal_independent(self):
        L=self.state();L.event(EVENTS[0]);self.assertBlocked(L,EVENTS[8])
        L.event(EVENTS[2]);L.event(EVENTS[8]);self.assertEqual(L.buckets["USD"]["settled"],0)
        for f,x in (("source","SYNTHETIC_PROVIDER"),("amount",201),("currency","JPY"),("verified",False)):
            self.assertBlocked(L,{**EVENTS[9],f:x})
        L.event(EVENTS[9]);self.assertEqual(L.buckets["USD"]["settled"],200)
        self.assertBlocked(L,{**EVENTS[9],"event_id":"NEW"})
    def test_withdrawal_failure(self):
        L=self.state();L.event(EVENTS[0]);L.event(EVENTS[2]);L.event(EVENTS[8])
        L.event(event("withdrawal_fail","FAIL",withdrawal_id="W1"))
        self.assertEqual(L.buckets["USD"]["available"],250);self.assertEqual(L.buckets["USD"]["transit"],0)
        self.assertBlocked(L,EVENTS[9])
    def test_refund(self):
        L=self.state();L.event(EVENTS[0]);self.assertBlocked(L,EVENTS[5]);L.event(EVENTS[2]);L.event(EVENTS[5])
        self.assertEqual(L.buckets["USD"]["refunds"],100);self.assertBlocked(L,EVENTS[4])
        self.assertBlocked(L,{**EVENTS[5],"event_id":"NEW","refund_id":"NEW","amount":201})
        self.assertBlocked(L,{**EVENTS[5],"event_id":"NEW"})
    def test_disputes(self):
        L=self.state();L.event(EVENTS[1]);L.event(EVENTS[3]);L.event(EVENTS[6])
        self.assertEqual(L.buckets["USD"]["reserved"],50);L.event({**EVENTS[7],"outcome":"won"})
        self.assertEqual(L.buckets["USD"]["available"],250)
        self.assertBlocked(L,{**EVENTS[7],"event_id":"NEW","outcome":"lost"})
        L=replay(ORDERS,EVENTS);self.assertEqual(L.buckets["USD"]["loss"],50)
    def test_reconciliation(self):
        L=replay(ORDERS,EVENTS);self.assertEqual(L.buckets["USD"],dict(gross=600,pending=0,available=150,reserved=0,transit=0,settled=200,fees=100,refunds=100,loss=50))
        s=copy.deepcopy(L.buckets);self.assertTrue(L.reconcile(s)["match"]);s["USD"]["settled"]+=1
        self.assertEqual(L.reconcile(s)["differences"]["USD.settled"],{"expected":200,"observed":201})
    def test_currency_minor_units(self):
        self.assertEqual(parse_minor_amount("USD","3.00"),300)
        self.assertEqual(parse_minor_amount("TWD","500"),500)
        self.assertEqual(parse_minor_amount("JPY","500"),500)
        for code,value in (("TWD","500.00"),("JPY","1.0"),("USD","3"),("USD","3.001"),("USD","-3.00"),("USD","03.00")):
            with self.assertRaises(Blocked):parse_minor_amount(code,value)
        L=Ledger([dict(id="TWORDER",merchant="TEST_MERCHANT",product="TEST_SOFTWARE",currency="TWD",amount=500)])
        L.event(event("capture","TWC",capture_id="TWCAP",order_id="TWORDER",amount=500,currency="TWD",merchant="TEST_MERCHANT",product="TEST_SOFTWARE",fee=20))
        L.event(event("release","TWR",capture_id="TWCAP"))
        self.assertEqual(L.buckets["TWD"]["available"],480)
        self.assertEqual(L.buckets["USD"]["available"],0)
    def test_currency_isolation(self):
        L=Ledger([ORDERS[0],{**ORDERS[1],"currency":"JPY"}])
        L.event(EVENTS[0]);L.event({**EVENTS[1],"currency":"JPY"});L.event(EVENTS[3]);self.assertBlocked(L,EVENTS[8])
    def test_bank_receipt_uniqueness(self):
        L=replay(ORDERS,EVENTS)
        L.event(event("withdrawal_request","E11",withdrawal_id="W2",currency="USD",amount=50))
        self.assertBlocked(L,event("withdrawal_settle","E12",withdrawal_id="W2",currency="USD",amount=50,bank_receipt="SYNTH_BANK_1"))
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"bad.json";p.write_text('{"x":1,"x":2}')
            with self.assertRaises(Blocked):read_json(p)
    def test_invalid_schema(self):
        L=self.state();self.assertBlocked(L,{**EVENTS[0],"unknown":1})
        self.assertBlocked(L,{**EVENTS[0],"amount":3.0})
        self.assertBlocked(L,{**EVENTS[0],"currency":"BTC"})
    def test_dispute_reservation_blocks_fulfillment(self):
        L=self.state();L.event(EVENTS[1]);L.event(EVENTS[3]);L.event(EVENTS[6])
        self.assertBlocked(L,event("fulfill","NEW",order_id="ORDER2"))
    def test_forged_snapshot(self):
        L=replay(ORDERS,EVENTS);s=copy.deepcopy(L.buckets);s["USD"]["available"]=True
        with self.assertRaises(Blocked):L.reconcile(s)
    def test_event_limit(self):
        L=self.state()
        for i in range(MAX_EVENTS):L.seen["X"+str(i)]="x" # instrumentation of exhausted event quota
        self.assertBlocked(L,EVENTS[0])
        with self.assertRaises(Blocked):replay(ORDERS,[EVENTS[0]]*(MAX_EVENTS+1))
    def test_all_cli(self):
        root=pathlib.Path(__file__).resolve().parent
        for exe,action in (("g-economic","status"),("g-economic","simulate"),("g-economic","verify"),("g-payment","status"),("g-payment","reconcile"),("g-payment","sandbox"),("g-payment","settlement-plan")):
            r=subprocess.run(["sh",str(root/exe),action],capture_output=True,check=True)
            json.loads(r.stdout)
class FiscalTest(unittest.TestCase):
    def test_tariff_illustration(self):
        x=tariff_illustration(1)
        self.assertEqual(x["fiscal_before_withdrawal"]["fee_usd_cents"],44)
        self.assertEqual(x["assumptions"]["fx_num"],312)
        self.assertFalse(x["eligible_hypothetical_withdrawal"]);self.assertFalse(x["actual_transfer"])
        y=tariff_illustration(300)
        self.assertTrue(y["eligible_hypothetical_withdrawal"])
        self.assertEqual(y["hypothetical_twd_post_bank_fee"],y["fiscal_before_withdrawal"]["converted_twd"]-100)
    def test_explicit_rounding(self):
        f=Fiscal(price_cents=101,fixed_fee_cents=2,fee_bps=100,refund_bps=125,tax_bps=501,fx_num=325,fx_den=10,living_twd=0,reserve_twd=0)
        self.assertEqual(f.calculate(3),dict(units=3,gross_usd_cents=303,fee_usd_cents=12,refund_usd_cents=4,net_usd_cents=287,converted_twd=93,estimated_tax_twd=5,operating_twd=0,living_twd=0,reserve_twd=0,surplus_twd=88))
    def test_break_even_minimal(self):
        for f in (Fiscal(),Fiscal(refund_bps=100),Fiscal(refund_bps=10000),Fiscal(fx_num=999,fx_den=1000)):
            n=f.break_even(10000)
            if n is not None:
                self.assertGreaterEqual(f.calculate(n)["surplus_twd"],0)
                self.assertTrue(all(f.calculate(i)["surplus_twd"]<0 for i in range(n)))
            else:self.assertTrue(all(f.calculate(i)["surplus_twd"]<0 for i in range(10001)))
    def test_refund_negative_rounding(self):
        f=Fiscal(fixed_fee_cents=1000,refund_bps=10000,fx_num=32,fx_den=3,living_twd=0,reserve_twd=0)
        self.assertEqual(f.calculate(1)["converted_twd"],-32)
    def test_bounds(self):
        for kw in ({"fx_den":0},{"fee_bps":10001},{"price_cents":True},{"living_twd":-1}):
            with self.assertRaises(Blocked):Fiscal(**kw)
        with self.assertRaises(Blocked):Fiscal().calculate(100001)
        with self.assertRaises(Blocked):Fiscal().break_even(100001)
if __name__=="__main__":unittest.main(verbosity=2)
