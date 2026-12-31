import unittest
from computational_conjugacy import *
class TestConjugacy(unittest.TestCase):
    def test_selected(self):
        bits=encode(verified_core(G))
        for shape in SHAPES:
            tape=reshape(bits,shape)
            for rank in (0,1,438,439,10534,10535):
                for remaining in (0,1,2):
                    s=State(shape,coordinate(shape,rank),tape,remaining)
                    for target in SHAPES:
                        self.assertEqual(transport(step(s),target),step(transport(s,target)))
                        self.assertEqual(output(transport(s,target)),output(s))
                        self.assertEqual(terminated(transport(s,target)),terminated(s))
    def test_native(self):self.assertEqual(native_examples(),12)
