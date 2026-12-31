import unittest
from ontology_model import *
class TestOntology(unittest.TestCase):
    def test_levels(self):
        d=model()
        self.assertEqual(set(d),{"source","candidate","external"})
        self.assertEqual(d["candidate"]["GMBC"],"UNPROVED")
        self.assertEqual(d["source"]["bytes"],1317)
        self.assertEqual(set(d["external"]["axes"]),set("SLMTWN"))
