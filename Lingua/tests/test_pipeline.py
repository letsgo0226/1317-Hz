from pathlib import Path
import hashlib,json,subprocess,tempfile,unittest,sys,wave,fitz
ROOT=Path(__file__).resolve().parents[1]
def call(*args):
    return subprocess.run(['sh',str(ROOT/'G-Lingua-Omega.sh'),*map(str,args)],capture_output=True,timeout=180)
class Pipeline(unittest.TestCase):
    def test_core(self):
        r=call('--verify-core');self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['bytes'],1317)
    def test_pipeline(self):
        src=ROOT/'tests/fixtures/original-en-two-pages.pdf'
        pre=hashlib.sha256(src.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as t:
            o=Path(t)/'result'
            r=call(src,'--ocr','--reverify','--lang','eng','--tts','--format','all','--out',o)
            self.assertEqual(r.returncode,0,r.stderr)
            text=(o/'text.txt').read_bytes()
            self.assertEqual(text,b'Read the text carefully.\n\x0c\nPreserve every word.')
            self.assertEqual((o/'audio/source.txt').read_bytes(),text)
            index=json.loads((o/'audio/speech-index.json').read_text())
            rows=index['segments'];self.assertEqual(rows[0]['start_sample'],0)
            self.assertEqual(rows[-1]['end_sample'],index['pcm_total_samples'])
            self.assertEqual(b''.join(x['source_text'].encode() for x in rows),text)
            self.assertTrue(all(a['end_sample']==b['start_sample'] for a,b in zip(rows,rows[1:])))
            self.assertTrue(any(x.get('layout_delimiter')=='form_feed' and x['start_sample']==x['end_sample'] for x in rows))
            with wave.open(str(o/'audio/speech.wav')) as w:
                self.assertEqual(w.getnframes(),index['pcm_total_samples'])
            self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),pre)
            with fitz.open(o/'searchable-candidate.pdf') as doc:
                self.assertEqual(len(doc),2)
                self.assertIn('Read the text carefully.',doc[0].get_text())
            original_text=(o/'text.txt').read_bytes()
            self.assertNotEqual(call(src,'--ocr','--lang','eng','--out',o).returncode,0)
            self.assertEqual((o/'text.txt').read_bytes(),original_text)
    def test_reject_no_action(self):
        with tempfile.TemporaryDirectory() as t:
            o=Path(t)/'x';self.assertNotEqual(call(ROOT/'tests/fixtures/original-en.pdf','--out',o).returncode,0)
            self.assertFalse(o.exists())
if __name__=='__main__':unittest.main()
