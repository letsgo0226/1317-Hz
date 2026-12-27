import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
import wave
import zipfile
from pathlib import Path

import gtts_documents as g


def simple_epub(path, *, container_path="OPS/book.opf", extra=(), drm=False):
    container = f"""<?xml version="1.0" encoding="UTF-8"?>
<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="{container_path}"/></rootfiles>
</container>"""
    package = """<?xml version="1.0"?>
<package xmlns="http://www.idpf.org/2007/opf"><manifest>
<item id="two" href="chap2.xhtml" media-type="application/xhtml+xml"/>
<item id="one" href="chap1.xhtml" media-type="application/xhtml+xml"/>
</manifest><spine><itemref idref="one"/><itemref idref="two"/></spine></package>"""
    with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype","application/epub+zip")
        z.writestr("META-INF/container.xml",container)
        z.writestr("OPS/book.opf",package)
        z.writestr("OPS/chap1.xhtml", "<html><head><title>hidden</title></head><body>"
                   "<h1>第一章</h1><p>閱讀與思考。</p><script>ignore()</script></body></html>")
        z.writestr("OPS/chap2.xhtml","<html><body><h2>第二章</h2><p>Ideas &amp; arguments.</p></body></html>")
        if drm:
            z.writestr("META-INF/encryption.xml", "<enc/>")
        for name, body in extra:
            z.writestr(name,body)


def simple_pdf(path):
    # Original synthetic fixture; minimal PDF written from scratch.
    stream = b"BT /F1 14 Tf 72 720 Td (Reading and reasoning.) Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream)+stream+b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    ]
    data = b"%PDF-1.4\n"
    offsets = [0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(data)); data += f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
    xref = len(data)
    data += f"xref\n0 {len(offsets)}\n".encode()+b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        data += f"{offset:010d} 00000 n \n".encode()
    data += f"trailer\n<< /Root 1 0 R /Size {len(offsets)} >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(data)


class DocumentsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.source = self.dir/"original.txt"
        self.source.write_bytes("\ufeff第一章：如何認識世界？\r\n哲學，reasoning，🙂，𝄞。\n\n[^1]: 原始註腳。\n  ".encode())
        self.plan = self.dir/"plan"
    def tearDown(self):
        self.tmp.cleanup()
    def build(self, size=32):
        return g.build_plan(self.source, self.plan, size)
    def check_partition(self, data, limit):
        segs = g.segment_utf8(data,limit)
        out = bytearray()
        for i,s in enumerate(segs):
            self.assertEqual(s["id"],i)
            self.assertEqual(s["start"],len(out))
            chunk = data[s["start"]:s["end"]]
            self.assertLessEqual(len(chunk),limit)
            self.assertGreater(len(chunk),0)
            self.assertEqual(g.sha256(chunk),s["sha256"])
            self.assertEqual(chunk.decode().encode(),chunk)
            out.extend(chunk)
        self.assertEqual(out,data)
        return segs

    def test_exact_unicode_crlf_bom_emoji_and_whitespace(self):
        m=self.build(13); raw=self.source.read_bytes()
        self.assertEqual(raw,(self.plan/"source.bin").read_bytes())
        self.assertEqual(raw,(self.plan/"extracted.txt").read_bytes())
        self.assertEqual(m["segments"],self.check_partition(raw,13))
        self.assertTrue(g.verify_plan(self.plan)["source_identity"])

    def test_randomized_unicode_400_cases(self):
        rng=random.Random(1317)
        chars = ["中","文","á","🙂","𝄞"," ","\r","\n","。","!","a","\u0301","\0","י","ก","字"]
        for _ in range(400):
            raw="".join(rng.choices(chars,k=rng.randrange(0,350))).encode()
            self.check_partition(raw,rng.randrange(4,300))

    def test_invalid_utf8_and_bounds(self):
        with self.assertRaises(UnicodeDecodeError):
            g.segment_utf8(b"\xff")
        for n in [0,3,4097,4.5,True]:
            with self.assertRaises(ValueError):
                g.segment_utf8(b"abc",n)

    def test_empty_source(self):
        self.source.write_bytes(b"")
        self.assertEqual(self.build()["segments"],[])
        result=g.verify_plan(self.plan)
        self.assertTrue(result["empty_text"])
        self.assertEqual(result["pending"],0)

    def test_whitespace_and_possible_heading(self):
        s=g.segment_utf8(b"  \n\n# Chapter one\n\n",480)
        self.assertIn("whitespace-only",s[0]["flags"])
        self.assertIn("possible-markdown-heading",s[1]["flags"])

    def test_nonoverwrite(self):
        m=self.build()
        with self.assertRaises(FileExistsError):
            self.build()
        self.assertEqual(g.verify_plan(self.plan)["source_sha256"],m["source_sha256"])

    def test_source_snapshot_tampering(self):
        self.build()
        p=self.plan/"source.bin"; p.write_bytes(p.read_bytes()+b"x")
        with self.assertRaisesRegex(ValueError,"source snapshot integrity"):
            g.verify_plan(self.plan)

    def test_extracted_tampering(self):
        self.build(); (self.plan/"extracted.txt").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"extracted text integrity"):
            g.verify_plan(self.plan)

    def test_manifest_tampering_and_recomputed_checkpoint(self):
        self.build(); p=self.plan/"manifest.json"; m=json.loads(p.read_text())
        m["segments"][0]["end"]-=1; p.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,"checkpoint/manifest"):
            g.verify_plan(self.plan)
        cp=self.plan/"checkpoint.json"; d=json.loads(cp.read_text())
        d["manifest_sha256"]=g.sha256(p.read_bytes()); cp.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"segment plan"):
            g.verify_plan(self.plan)

    def test_record_resume_and_audio_tampering(self):
        m=self.build()
        artifact=self.dir/"segment.wav"
        with wave.open(str(artifact),"wb") as out:
            out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000)
            out.writeframes(b"\x01\x00"*20)
        rec=g.record_artifact(self.plan,0,artifact,{"engine":"test-fixture","speed":0.75})
        self.assertEqual(rec["sha256"],g.sha256(artifact.read_bytes()))
        self.assertEqual(rec["segment_sha256"],m["segments"][0]["sha256"])
        self.assertEqual(len(g.pending_segments(self.plan)),len(m["segments"])-1)
        with self.assertRaisesRegex(ValueError,"already recorded"):
            g.record_artifact(self.plan,0,artifact,{})
        p=self.plan/"artifacts"/"000000.wav"; p.write_bytes(b"corrupted")
        with self.assertRaisesRegex(ValueError,"artifact integrity"):
            g.pending_segments(self.plan)

    def test_lock_and_explicit_orphan_recovery(self):
        self.build(); lock=self.plan/".checkpoint.lock"; lock.write_text("123")
        fixture=self.dir/"fixture.json"; fixture.write_text('{"fixture":true}')
        with self.assertRaises(FileExistsError):
            g.record_artifact(self.plan,0,fixture,{})
        lock.unlink()
        orphan=self.plan/"artifacts"/"000000.json"; orphan.write_bytes(fixture.read_bytes())
        with self.assertRaises(FileExistsError):
            g.record_artifact(self.plan,0,fixture,{})
        g.record_artifact(self.plan,0,orphan,{"recovery":"explicit orphan"})
        self.assertEqual(g.verify_plan(self.plan)["recorded"],1)
        self.assertFalse(lock.exists())

    def test_markdown_preserved_and_not_rendered(self):
        self.source=self.dir/"reading.md"
        self.source.write_bytes(b"# Heading\n\n**Important:** $x^2$.\n\n[^1]: Note\n")
        m=self.build(32)
        self.assertEqual((self.plan/"extracted.txt").read_bytes(),self.source.read_bytes())
        self.assertEqual(m["source_format"],".md")

    def test_epub_spine_order_and_binary_provenance(self):
        self.source=self.dir/"book.epub"; simple_epub(self.source)
        m=self.build()
        output=(self.plan/"extracted.txt").read_text()
        self.assertLess(output.index("第一章"),output.index("第二章"))
        self.assertIn("Ideas & arguments.",output)
        self.assertNotIn("ignore()",output); self.assertNotIn("hidden",output)
        self.assertEqual((self.plan/"source.bin").read_bytes(),self.source.read_bytes())
        self.assertFalse(g.verify_plan(self.plan)["source_identity"])
        self.assertEqual(m["extraction"]["mode"],"epub-spine-visible-text")
        for item in m["extraction"]["members"]:
            self.assertGreaterEqual(item["derived_end"],item["derived_start"])

    def test_epub_zip_traversal_and_duplicate(self):
        self.source=self.dir/"book.epub"
        simple_epub(self.source,extra=[("../outside.txt","no")])
        with self.assertRaisesRegex(ValueError,"archive member"):
            self.build()
        self.plan=self.dir/"plan2"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            simple_epub(self.source,extra=[("OPS/chap1.xhtml","dup")])
        with self.assertRaisesRegex(ValueError,"archive member"):
            self.build()

    def test_epub_drm_and_external_references(self):
        self.source=self.dir/"book.epub"; simple_epub(self.source,drm=True)
        with self.assertRaisesRegex(ValueError,"encrypted"):
            self.build()
        self.plan=self.dir/"plan2"
        simple_epub(self.source,container_path="https://example.invalid/book.opf")
        with self.assertRaisesRegex(ValueError,"external"):
            self.build()

    @unittest.skipUnless(shutil.which("pdftotext"),"local pdftotext not present")
    def test_pdf_synthetic_text_layer(self):
        self.source=self.dir/"book.pdf"; simple_pdf(self.source)
        m=self.build()
        output=(self.plan/"extracted.txt").read_text()
        self.assertIn("Reading and reasoning.",output)
        self.assertEqual((self.plan/"source.bin").read_bytes(),self.source.read_bytes())
        self.assertEqual(m["extraction"]["mode"],"pdf-pdftotext-layout")
        self.assertFalse(g.verify_plan(self.plan)["source_identity"])

    def test_cli_roundtrip(self):
        cmd=[sys.executable,str(Path(g.__file__).resolve())]
        result=subprocess.run(cmd+["plan",str(self.source),str(self.plan),"--max-bytes","12"],
                              capture_output=True,check=True,text=True)
        self.assertTrue(json.loads(result.stdout)["source_identity"])
        result=subprocess.run(cmd+["pending",str(self.plan)],capture_output=True,check=True,text=True)
        self.assertGreater(len(json.loads(result.stdout)),0)

    def test_source_symlink_rejected(self):
        symlink=self.dir/"linked.txt"; symlink.symlink_to(self.source)
        with self.assertRaisesRegex(ValueError,"non-symlink"):
            g.build_plan(symlink,self.plan)

if __name__=="__main__":
    unittest.main()
