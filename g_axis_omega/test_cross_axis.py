import unittest
from axis_registry import *
from cross_axis_operators import *
from safety_gate import Gate
class CrossAxis(unittest.TestCase):
    def test_all_nine(self):
        self.assertEqual(len(OPERATORS),9)
        for op in OPERATORS.values():
            v=Value(op.source,"sample",Evidence.UNVERIFIED)
            out=AxisTransformation(op,v,Gate(True,False,True,1))
            self.assertEqual((out.axis,out.data,out.evidence),(op.target,"sample",Evidence.UNVERIFIED))
            self.assertEqual(decode(encode(out)),out)
    def test_denied_and_mismatch(self):
        for op in OPERATORS.values():
            v=Value(op.source,"sample")
            for ctx in [Gate(False,False,True,1),Gate(True,True,True,1),Gate(True,False,False,1),Gate(True,False,True,0)]:
                with self.assertRaises(ValueError):op(v,ctx)
            with self.assertRaises(ValueError):op(Value(next(a for a in Axis if a!=op.source),"x"),Gate(True,False,True,1))
    def test_composition(self):
        v=Value(Axis.N,"candidate")
        ops=(LanguageToNetwork,NetworkToMemory,MemoryToLogic,LogicToLanguage)
        self.assertEqual(AxisComposition(ops,v,Gate(True,False,True,4)),v)
        with self.assertRaises(ValueError):AxisComposition(ops,v,Gate(True,False,True,3))
        with self.assertRaises(ValueError):AxisComposition((LanguageToNetwork,LogicToLanguage),v,Gate(True,False,True,2))
    def test_product_injection(self):
        p=initial();v=Value(Axis.S,"local")
        q=AxisInjection(p,v)
        self.assertEqual(AxisProjection(q,Axis.S),v)
        for a in list(Axis)[1:]:self.assertEqual(AxisProjection(p,a),AxisProjection(q,a))
