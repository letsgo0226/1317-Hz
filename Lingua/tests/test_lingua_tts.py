import hashlib,json,pathlib,subprocess,tempfile,unittest,wave
from lingua_tts import prepare_segments,render,Blocked,check_locale,RATE
ROOT=pathlib.Path(__file__).resolve().parent
class TTS(unittest.TestCase):
    def test_utf8_roundtrip(self):
        data='讀書。\r\n\f\nRead.\n'.encode()
        rows=prepare_segments(data,['zh-TW','en-US','en-US','en-US'])
        self.assertEqual(b''.join(x['source_text'].encode('utf-8') for x in rows),data)
        for x in rows:self.assertEqual(data[x['source_utf8_start']:x['source_utf8_end']],x['source_text'].encode())
        self.assertEqual(rows[1]['layout_delimiter'],'form_feed');self.assertEqual(rows[1]['spoken_input'],'')
    def test_validation(self):
        for bad in (b'\xff', b'A\x00B', b'X'*161,b' \n',b'',b'a\n'*65):
            with self.subTest(bad=bad[:20]),self.assertRaises(ValueError):
                prepare_segments(bad,['en-US'])
        with self.assertRaises(Blocked):
            prepare_segments(b'A\nB\n',['a','b','c'])
    def test_flite_unsupported(self):
        for s,lang,voice in [('漢字','en-US','slt'),('hello','de-DE','slt'),('$$','en-US','slt'),('hello','en-US','wrong')]:
            with self.subTest(s=s,lang=lang,voice=voice),self.assertRaises(Blocked):
                check_locale({'spoken_input':s,'language':lang},'flite',voice)
    def test_real_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=pathlib.Path(tmp);src=d/'text.txt';raw=b'One first line.\n\f\nOne last line.\n';src.write_bytes(raw)
            o=d/'out';m=render(src,o,engine='flite',voice='slt',formats=('wav','mp3','m4b'))
            self.assertEqual((o/'source.txt').read_bytes(),raw)
            self.assertEqual(m['input_sha256'],hashlib.sha256(raw).hexdigest())
            with wave.open(str(o/'speech.wav'),'rb') as w:
                self.assertEqual(w.getnframes(),m['pcm_total_samples'])
                self.assertEqual(w.getframerate(),RATE)
                for r in m['segments']:
                    self.assertEqual(w.tell(),r['start_sample'])
                    b=w.readframes(r['end_sample']-r['start_sample'])
                    self.assertEqual(hashlib.sha256(b).hexdigest(),r['segment_pcm_sha256'])
                self.assertEqual(w.tell(),w.getnframes())
            self.assertEqual(m['segments'][1]['start_sample'],m['segments'][1]['end_sample'])
            for filename,r in m['outputs'].items():
                self.assertTrue(r['full_decode_passed'])
                self.assertEqual(r['sha256'],hashlib.sha256((o/filename).read_bytes()).hexdigest())
            with self.assertRaises(Blocked):render(src,o,engine='flite',voice='slt')
    def test_no_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=pathlib.Path(tmp); p=d/'text';p.write_text('讀書。');o=d/'out'
            with self.assertRaises(Blocked):render(p,o,engine='flite',languages=('zh-TW',))
            self.assertFalse(o.exists())
            with self.assertRaises(Blocked):render(p,o,engine='melo-onnx',languages=('zh-TW',),speed=.75)
            self.assertFalse(o.exists())
if __name__=='__main__':unittest.main(verbosity=2)
