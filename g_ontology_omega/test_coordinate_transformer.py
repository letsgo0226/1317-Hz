import unittest
from coordinate_transformer import *
class TestCoordinate(unittest.TestCase):
    def test_all(self):self.assertEqual(exhaustive(),10536*64)
    def test_bad(self):
        for i in (-1,10536,True):
            with self.assertRaises(ValueError):coordinate(SHAPES[0],i)
