import unittest
from pathlib import Path
from tensor_codec import *
from coordinate_system import *
class Coordinates(unittest.TestCase):
    def test_exhaustive_coordinates(self):
        b=encode(verified_core(Path(__file__).resolve().parent/"1317-Hz.sh"))
        for shape in SHAPES:
            t=reshape(b,shape)
            for i in range(10536):
                c=coordinate(shape,i);self.assertEqual(index(shape,c),i);self.assertEqual(project(t,shape,c),b[i])
                for target in SHAPES:self.assertEqual(index(target,transfer(shape,target,c)),i)
    def test_invalid(self):
        for bad in [-1,10536]:
            with self.assertRaises(ValueError):coordinate((10536,),bad)
        with self.assertRaises(ValueError):index((24,439),(24,0))
