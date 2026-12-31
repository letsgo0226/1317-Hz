# G–BIT–Ω v1.0.0

A finite bitwise, externally specified program-generation experiment, based
on the immutable 1317-byte G, SHA-256
94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a.
The exact G.bits contains 10536 ASCII 0/1 digits, MSB first, no newline,
and preserves leading zero bits. It is not extra intelligence.

## Native experiment
Native symbols: blank=0, bit0=1, bit1=2. The explicit identity scan table
reads either data bit and advances one cell, preserving the value.
We checked the full G.bits in windows 4096, 2048, 1024 and 511: respectively
3, 6, 11 and 21 actual native calls, q=0 and head=10536, every sparse
cell preserved, and final exact bit roundtrip. Both operations reject more than 256 native calls per invocation. Every window validates
input and native output, with local offsets rebased into global sparse
positions. The virtual blank at a window boundary is not a true global
halt. General TM continuation is NOT established. The adapter is copied
from g_pure_omega/segmented.py at 18f1660a0265a441dc88f86d9edb1aff762c7a0f
with one added future annotation import for Python 3.9 compatibility.

For the native program generator, the external Python template spells out
the entire retrieval launcher. The host converts its bits into explicit
per-position transition rules [q,0,q+1,bit+1,1]. Each native invocation
starts on blank tape, with q as global offset, local head zero, <=1024
rules/steps, and advances to the next global q. Head, q, every cell and halt
are checked and rebased between blocks. The 1112-byte launcher (8896 bits)
was emitted via nine actual native calls using 157920 serialized rule
bytes, not inferred or compressed knowledge from the 1317-byte source.
No arbitrary generated program is executed during generation.

## Generated conversation launcher
generated_chat.py deterministically invokes only a local, pinned
G–AKASHA–ONLINE interface whose component hashes are independently checked,
including immutable G. The external adapter must already be installed.
It rejects missing or modified files. The launcher is a retrieval interface,
not an independent generative AI, a universal knowledge oracle, or a trained
model. Source attribution is provided by the verified retrieval interface.
No external model, API key, paid tool, personal data, or unverified remote
execution is used. Offline synthetic fixture tests exercised /offline,
/seed and /exit, and corruption rejection. A separate root check used the
existing verified hybrid installation to run /omega True, /offline,
/memory synthetic note and /exit.

## Strategy comparison
size_report.json records one local offline experiment for A (direct codec),
B (finite state scan), C (external grammar), D (native blank-tape emitter),
E (actual G quine), F (local verification analogue of pinned online
loading), and G (hybrid). Python allocation peak excludes native child
memory. Null means not separately measured, zero external bytes means no
new transfer for the local run, not that dependencies cost zero bytes.
Generated outputs differ in task and capability; speed comparisons are not
universal optimization results. The full bit-generator static capsule
exceeds 2048 bytes (see report), even before the external retrieval engine.
No global minimum or proof of GBUGC/AFCC is claimed.

Prior measured **online** loading is separately documented in
[previous public report](https://github.com/letsgo0226/1317-Hz/blob/6e2c4644680c9f750efc6b0dcacec16c4901e035/g_minimal_bootstrap_omega/size_report.json):
direct verified Akasha 32355 downloaded bytes, 27.195729 seconds,
peak child RSS 12160 KiB, 28446 installed regular bytes before SQLite;
hybrid fresh download 42643 bytes, 60.280438 seconds, 14336 KiB peak child
RSS, 38583 installed bytes. These are inherited actual prior measurements,
not a new BIT online test. Their memory measurement differs from tracemalloc.
Prior compact native-only capsule 1698 bytes (381-byte loader) is within
2048; this does not include a complete online AI.

## Installation and reproduction
The previously verified 387-byte installer one-liner (excluding terminating
newline) is preserved verbatim in VerifiedOneLiner.txt. It installs the
verified **prior** minimal bootstrap and retrieval assistant, not an
independent full BIT AI. Run ~/G after installation. On actual iSH the
user must execute; local and Alpine compatibility results are not device
verification. The generated launcher can also be tested separately using
the installed pinned retrieval interface; no new installer is introduced.

    python3 -B -m unittest discover -s g_bit_omega -p 'test_translator.py' -v
    python3 -B g_bit_omega/translator.py > /tmp/generated.py
    cmp /tmp/generated.py g_bit_omega/generated_chat.py
    python3 -B g_bit_omega/compare.py
    lean -DwarningAsError=true g_bit_omega/g_bit_omega.lean
    (cd g_bit_omega; sha256sum -c SHA256SUMS)

Actual local Python tests: 10 passed. Actual Lean 4.19.0 (11 named proofs,
all 10 requested names plus scan_output) passed; standard propext and
Quot.sound only. Failed first compilation retained in lean-attempt1.log,
where error recovery reported sorryAx; final lean.log has no errors or
sorryAx. Lean model is an abstract eight-Boolean byte and finite identity
scan, not proof of native G execution, source hash security, Python parser
or external model correctness. CI pending publication; no real iSH device
or broad AI benchmark verified.
