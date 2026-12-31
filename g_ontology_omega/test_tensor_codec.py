import unittest
from pathlib import Path
from tensor_codec import *
ROOT=Path(__file__).resolve().parent
class TensorTests(unittest.TestCase):
    def test_all_shapes(self):
        b=verified_core(ROOT/"1317-Hz.sh");bits=encode(b)
        self.assertEqual(len(bits),10536)
        for shape in SHAPES:self.assertEqual(decode(flatten(reshape(bits,shape),shape)),b)
    def test_all_bytes_leading_zero(self):
        self.assertEqual(decode(encode(bytes(range(256)))),bytes(range(256)))
        self.assertEqual(encode(b"\x00"),(0,)*8)
    def test_invalid(self):
        with self.assertRaises(ValueError):decode((0,1))
        with self.assertRaises(ValueError):reshape((0,)*10536,(439,24))
        with self.assertRaises(ValueError):flatten(((0,),),(24,439))
