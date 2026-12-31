"""Actual CLI six-turn and nine-turn user-specified acceptance sequences, using synthetic local HOME."""
import json,os,tempfile,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MATH=["請計算三分之一加五分之二。","再乘以三。","為什麼？","換算成小數。","原來第一個問題的答案是多少？","這個計算是否需要上網？"]
PHIL=["什麼是哲學？","柏拉圖如何理解哲學？","他的老師是誰？","兩個人的思想有什麼差異？","請構造一則思想實驗。","請將其轉換為形式邏輯論證。","請檢查其有效性。","請提出最強的反對意見。","請重新建立完整論證。"]
def run(text):
    with tempfile.TemporaryDirectory() as h:
        d=Path(h)/".g-online";d.mkdir()
        (d/"settings.json").write_text(json.dumps({"online":False,"automatic":False,"lang":"auto","legacy":False}))
        r=subprocess.run([sys.executable,"-IB",str(ROOT/"assistant.py")],input="\n".join(text+["/stop"])+"\n",text=True,capture_output=True,timeout=60,env=dict(os.environ,HOME=h))
        assert r.returncode==0,r.stderr
        assert "OFFLINE_USER_SELECTED" in r.stdout
        return r.stdout
class Acceptance(unittest.TestCase):
    def test_arithmetic_conversation(self):
        out=run(MATH)
        rows=[json.loads(x[3:]) for x in out.splitlines() if x.startswith("G> {")]
        self.assertEqual(len(rows),6)
        self.assertEqual(rows[0]["exact"],"11/15")
        self.assertEqual(rows[1]["exact"],"11/5")
        self.assertEqual(rows[2]["previous"]["exact"],"11/5")
        self.assertEqual(rows[3]["decimal"],"2.2")
        self.assertEqual(rows[4]["exact"],"11/15")
        self.assertTrue(rows[5]["local_only"])
        self.assertTrue(all(r["network_requests"]==0 for r in rows))
    def test_philosophy_conversation(self):
        out=run(PHIL)
        self.assertIn("柏拉圖的老師是蘇格拉底",out)
        self.assertIn("共同關注知識",out)
        self.assertIn("虛構、非歷史事實",out)
        self.assertIn("形式表示",out)
        self.assertIn("結論有效",out)
        self.assertIn('反模型：{"p": true, "q": false}',out)
        self.assertIn("修正：將結論限為既定測試範圍內",out)
        self.assertIn("https://plato.stanford.edu/entries/plato/",out)
        self.assertNotIn("DIALOGUE ERROR",out)
if __name__=="__main__":unittest.main()
