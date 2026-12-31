import unittest,json
from ontology_runtime import OntologyChat
class TestRuntime(unittest.TestCase):
    def test_local_commands(self):
        c=object.__new__(OntologyChat)
        for cmd in ("/ontology","/origin","/tensor","/provenance","/verify"):
            self.assertIsInstance(json.loads(c.handle(cmd)),dict)
        self.assertEqual(json.loads(c.handle("/verify"))["source_reconstruction"],"PASS")
