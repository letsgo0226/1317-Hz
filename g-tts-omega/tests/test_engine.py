import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import hybrid,gtts
class T(unittest.TestCase):
 def test_core(self):self.assertEqual(gtts.verify_g(),gtts.SHA)
 def test_routes(self):
  t='哲學。 John Locke 說 régime 與 Hegel。第 12 頁 → 驗證。'
  r=hybrid.route(t);self.assertEqual(''.join(x['source'] for x in r),t)
  self.assertEqual([(x['voice'],x['spoken']) for x in r if x['voice'] in {'en','fr','de'}],[('en','John Locke'),('fr','régime'),('de','Hegel')])
  self.assertIn('一二',[x['spoken'] for x in r]);self.assertIn('導向',[x['spoken'] for x in r])
  self.assertFalse(any(x['voice']=='unresolved' for x in r))
 def test_unresolved(self):
  r=hybrid.route('文本😺')
  self.assertTrue(any(x['voice']=='unresolved' for x in r))
  with self.assertRaises(ValueError):hybrid.groups(r)
 def test_layout(self):
  t='===\n----\n**標題**\n';r=hybrid.route(t);self.assertEqual(''.join(x['source'] for x in r),t)
 def test_chunks(self):
  t='哲學。文字與真理。\n'+('測試內容' * 40)+'?'
  self.assertEqual(''.join(gtts.chunks(t)),t.replace('\n',''))
 def test_approximate(self):
  r=hybrid.route('Ātman')
  self.assertIn('approximate',r[0]['note'])
 def test_ideographic_zero(self):
  self.assertEqual(hybrid.route('〇')[0]['spoken'],'零')
if __name__=='__main__':unittest.main()
