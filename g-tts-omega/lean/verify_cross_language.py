"""Independent finite cross-check of actual G against Python and Lean model.
No files are submitted, no network is needed, and no private data is used.
"""
import hashlib
import itertools
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CORE = HERE / "1317-Hz.sh"
EXPECTED_SHA256 = "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
EXPECTED_BLOB = "592fe64bd5be2d785df035249272f3e1dc52dad5"
C = CORE.read_bytes()
assert len(C) == 1317 and hashlib.sha256(C).hexdigest() == EXPECTED_SHA256
assert hashlib.sha1(b"blob " + str(len(C)).encode() + b"\0" + C).hexdigest() == EXPECTED_BLOB
def g(*args):
    return subprocess.check_output(["bash", str(CORE), *args], timeout=5)
assert g("quine") == C
assert int(g("self").strip(), 16) == int.from_bytes(b"\x01" + C, "big")
assert g("decode", g("self").decode().strip()) == C
assert g("omega") == b"True\n"

def e_model(xs):
    value = 1
    for byte in xs:
        value = value * 256 + byte
    return value

def d_model(fuel, value):
    little = []
    while value != 1 and fuel > 0:
        value, byte = divmod(value, 256)
        little.append(byte)
        fuel -= 1
    return bytes(reversed(little)) if value == 1 else None

texts = [
    "", "a", "\0", "\0a", "a\0", "繁體中文", "哲學理性", "美佳",
    "王駘", "語言哲學", "Cosmic Love", "理性 reason", "日本語", "한국어",
    "Español", "français", "Deutsch", "العربية", "नमस्ते", "தமிழ்",
    "สวัสดี", "Ελληνικά", "Русский", "👋", "音訊🎧", "A\nB", "A\r\nB",
    "é", "e\u0301", "繁體中文、English 123"
]
lines = ['import «G-TTS-Omega»', 'namespace GTTS', 'set_option maxHeartbeats 2000000']
checks = []
for text in texts:
    raw = text.encode("utf-8")
    exact = int.from_bytes(b"\x01" + raw, "big")
    assert e_model(raw) == exact and d_model(len(raw), exact) == raw
    assert g("decode", hex(exact)) == raw
    arr = json.dumps(list(raw))
    lines += [
        f"example : encodeBE {arr} = {exact} := by decide",
        f"example : decodeBE {len(raw)} {exact} = some {arr} := by decide",
    ]
    checks.append({"unicode": text, "byte_count": len(raw), "integer_hex": hex(exact)})
# Abstract byte domain includes invalid UTF-8; actual G's CLI returns UTF-8 text.
# Test the abstract model exhaustively on alphabet × length <= 5, not G CLI for invalid UTF-8.
alphabet = [0, 1, 127, 128, 255]
count = 0
for n in range(6):
    for xs in itertools.product(alphabet, repeat=n):
        raw = bytes(xs)
        code = e_model(raw)
        assert code == int.from_bytes(b"\x01" + raw, "big")
        assert d_model(n, code) == raw
        count += 1
for raw in [b"\x80", b"\xff", b"\xc0\xaf"]:
    code = e_model(raw)
    assert d_model(len(raw), code) == raw
    p = subprocess.run(["bash", str(CORE), "decode", hex(code)], capture_output=True, timeout=5)
    assert p.returncode != 0 and b"UnicodeDecodeError" in p.stderr

lines += ["end GTTS"]
candidate = "\n".join(lines)+"\n"
target = HERE/"GTTSConcreteTests.lean"
if "--generate" in sys.argv:
    target.write_text(candidate)
else:
    assert target.read_text() == candidate
report = {
    "core_source": "https://raw.githubusercontent.com/letsgo0226/1317-Hz/main/1317-Hz.sh",
    "core_bytes": len(C), "core_sha256": hashlib.sha256(C).hexdigest(),
    "git_blob_sha1": EXPECTED_BLOB, "core_quine_self_decode_omega": "4 PASS",
    "actual_g_utf8_cases": len(checks), "lean_executable_examples": 2 * len(checks),
    "abstract_model_finite_byte_cases": count, "invalid_utf8_cli_rejections": 3,
    "cases": checks,
    "limits": "Concrete finite test, not full semantic refinement. G decode currently requires UTF-8 output. Natural speech not claimed reversible.",
}
print(json.dumps(report, ensure_ascii=False, indent=2))
