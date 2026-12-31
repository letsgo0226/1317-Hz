import unittest,json
import assistant,dialogue,deterministic_tools as dt
from native_subset import run_tokens,lex
from network_diagnostics import Diagnostics
import evaluate_dialogue as ed
import horn
class Tests(unittest.TestCase):
 def test_seven(self):r,_=ed.conversation();self.assertEqual(len(r),7)
 def test_valid_and_invalid(self):
    self.assertTrue(dialogue.evaluate_argument(["not p or q","p"],"q",assistant.native_bool)["valid"])
    self.assertFalse(dialogue.evaluate_argument(["q"],"p",assistant.native_bool)["valid"])
 def test_inconsistent(self):
    r=dialogue.evaluate_argument(["p","not p"],"q");self.assertTrue(r["valid"]);self.assertFalse(r["premises_satisfiable"])
 def test_injection(self):
    for f in ("__import__('os')","p+q","a.b","p == q"):
      with self.assertRaises(ValueError):dialogue.evaluate_argument([f],"p")
 def test_abduction(self):
    r=dt.abduce(["not p or q"],"q",["p","r"]);self.assertEqual(r["minimal_candidates"],[["p"]])
 def test_economy(self):
    d={"gross":"19","fees":"2.09","costs":"0","upfront":"0","eligibility":True,"ai_permitted":True,"safe":True,"authorized_research":True}
    self.assertTrue(dt.economy(d,assistant.native_bool)["research_candidate"])
    d["eligibility"]=None;self.assertFalse(dt.economy(d,assistant.native_bool)["research_candidate"])
 def test_ambiguous(self):
    d=dialogue.Dialogue();r=d.process("兩者有何差異？");self.assertEqual(r["IR"]["intent"],"clarify")
 def test_unknown(self):self.assertIsNone(dialogue.Dialogue().process("柏拉圖幾歲逝世？"))
 def test_diagnostics_429(self):
    class Web:
      def fetch(self,url):raise ValueError("HTTP status 429")
    def wiki(*a):raise AssertionError("Should stop")
    d=Diagnostics(Web(),wiki)
    with self.assertRaises(ValueError):d.search("philosophy","en")
    self.assertEqual(d.trace[0]["http"],"429")
 def test_diagnostics_fallback(self):
    class Web:
      def fetch(self,url):raise OSError("network")
    d=Diagnostics(Web(),lambda *args:[{"title":"a","source":"https://example.org","text":"x"}])
    r=d.search("plato","en");self.assertIn("fallback",r["provider"]);self.assertEqual(d.trace[-1]["result_count"],1)
 def test_openalex_metadata(self):
    class Web:
      def fetch(self,url):return url,"application/json",json.dumps({"results":[{"id":"https://openalex.org/W123","display_name":"Test"}]})
    d=Diagnostics(Web(),None);self.assertEqual(d.bibliographic("test","OpenAlex")[0]["kind"],"BIBLIOGRAPHY")
 def test_wikidata_link(self):
    class Web:
      def fetch(self,url):return url,"application/json",json.dumps({"search":[{"id":"Q123","label":"Test"}]})
    d=Diagnostics(Web(),None);self.assertEqual(d.bibliographic("test","Wikidata")[0]["kind"],"LINK_ONLY")
 def test_horn_chain(self):
    r=horn.reason({"facts":[["edge","a","b"],["edge","b","c"]],"rules":[{"head":["reach","?x","?y"],"body":[["edge","?x","?y"]]},{"head":["reach","?x","?z"],"body":[["reach","?x","?y"],["edge","?y","?z"]]}],"query":["reach","a","c"]})
    self.assertEqual(r["status"],"DERIVED_IN_FINITE_MODEL");self.assertTrue(r["fixed_point"]);self.assertEqual(r["matches"][0]["atom"],("reach","a","c"))
 def test_horn_unknown(self):
    r=horn.reason({"facts":[["edge","a","b"]],"rules":[],"query":["edge","b","a"]})
    self.assertEqual(r["status"],"NOT_ENTAILED_IN_FINITE_CLOSURE")
 def test_horn_unsafe_rule(self):
    with self.assertRaises(ValueError):horn.reason({"facts":[["edge","a","b"]],"rules":[{"head":["goal","?z"],"body":[["edge","?x","?y"]]}],"query":["goal","?x"]})
 def test_horn_unify(self):
    self.assertIsNone(horn.unify(("r","?x","?x"),("r","a","b"),{}))
    self.assertEqual(horn.unify(("r","?x","?x"),("r","a","a"),{}),{"?x":"a"})
if __name__=="__main__":unittest.main()
