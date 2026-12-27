# G–TTS–Ω 文件規劃、來源完整性與斷點檢查模組

Version 0.1.0 — bounded local document planner and restart checkpoint. Python
3.10+ standard library; PDF text extraction optionally uses Poppler
`pdftotext`. No network calls, no TTS API, and no changes to canonical G.

## 中文操作方式

在此資料夾執行：

```sh
python3 gtts_documents.py plan book.txt new-job --max-bytes 480
python3 gtts_documents.py verify new-job
python3 gtts_documents.py pending new-job
# 由外部、經授權的語音生成器生成第 0 段；這個模組只登記成品：
python3 gtts_documents.py record new-job 0 clip.wav \
  --parameters-json '{"engine":"my-local-engine","model_sha256":"...","speed":0.75}'
python3 gtts_documents.py verify new-job
python3 gtts_documents.py pending new-job
```

`plan` 需要一個不存在的新資料夾，不會覆寫舊任務。規劃結果是：

- `source.bin`: 原始**位元組**，不修改來源文件，保存 SHA-256。
- `extracted.txt`: TXT/Markdown 與原始 UTF-8 位元組相同；EPUB/PDF 則是衍生文字，不代表視覺文本完全還原。
- `manifest.json`: 來源／衍生文字長度與雜湊、抽取方式、每段連續的半開區間 `[start,end)`、段雜湊及候選章節／註腳標記。
- `checkpoint.json`: 綁定 manifest 的 SHA-256，記錄已保存的每段產物位元組、SHA-256 與生成參數。
- `artifacts/`: 逐段產物，不覆寫同名成品。

使用二進位讀取及 manifest 的半開位元組區間存取分段；不要以 Unicode 字元索引切割位元組。
每段可獨立 UTF-8 解碼且重組後與衍生文字逐位元組相同。長句在適當標點／合法字元邊界分段；保留
BOM、CRLF、Markdown 標記與特殊字元。章節與註腳標記僅是提示，不是完整語義解析。
文字正規化、Markdown 呈現、數學發音及註腳朗讀策略須由下游模組另行定義及記錄。

PDF 使用本機文字層抽取，無 OCR；版面、公式、閱讀順序、圖像或字型造成的缺字均未保證。
EPUB 僅支援單一 rootfile、UTF-8 HTML/XHTML spine，拒絕 DRM／加密、外部連結、
越界路徑、重複成員及非 HTML spine。圖片／CSS 排版／非線性內容語義不保證；原始二進位獨立保存。
無法確定完整性或抽取失敗時應保留限制，不把空輸出當成讀完一本書。

## English architecture and bounds

`segment_utf8(data, max_bytes)` exactly partitions valid UTF-8 code units.
`build_plan(source, directory, max_bytes)` snapshots bytes, extracts if needed,
segments and writes an immutable manifest. `verify_plan(directory)` recomputes
and cross-checks segmentation, source/extracted hashes, explicit interval coverage
and every recorded artifact's bytes/hash. `pending_segments(directory)` returns
only currently unrecorded segments after verification. `record_artifact` copies
the named local artifact without overwrites and stores caller-supplied parameters.
It does **not** test audio decoding, pronunciation, missing spoken words, naturalness,
acoustic equivalence, or audio→text reversibility.

Limits: 16 MiB source, 8 MiB extracted bytes, 4–4096 bytes per segment, 100,000
segments, 4096 EPUB member entries, 4 MiB per member / 32 MiB total declared
uncompressed content, 30 s PDF subprocess timeout (POSIX additionally limits output
file size), 128 MiB per artifact, 8 KiB generation parameters.
Parsing only trusted/authorized files in an isolated execution environment is
recommended; these bounds are not an exhaustive PDF/ZIP security proof. EPUB
container/package XML rejects DOCTYPE/ENTITY; HTMLParser never runs scripts.
PDF extraction was tested with the local Poppler binary on Linux only.

The checkpoint uses a single-writer lock and same-directory temporary file,
file fsync and atomic replace (process-restart consistency, not a proved
power-loss durability protocol). If interruption leaves a lock, first ensure
no writer is active; then remove **only that stale lock** manually and run
`verify`. If an artifact was written before the checkpoint commit, explicitly
record that same in-plan artifact path as the input (checks its hash); otherwise
neither the output file nor existing checkpoint is silently overwritten.

Source snapshot and checkpoint are intentionally separate provenance records.
Their integrity comparisons are not signatures or protection from a malicious
writer who can rewrite every file: an external manifest digest or signature is
necessary for independent tamper evidence. Never publish real reading files or
private job directories. Public CI should use only synthetic/public-domain
authorized fixtures.

## Reproduction

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v
```

Actual local tests: 18 passing test methods, including 400 seeded randomized
UTF-8 reconstruction cases; source/extracted/manifest/artifact tamper rejection,
resumable checkpoint, no overwrite, orphan recovery, lock contention, Markdown
byte identity, synthetic EPUB spine order and rejection cases, and a synthetic
one-page PDF text layer, CLI and symlink checks. PDF test explicitly skips if local
`pdftotext` is not present; here it passed. No private or external test materials.
CI reports actual output; the private archival test log is not part of the public subset.

Status: bounded partial ST02/ST08/ST10 implementation and tests. No claim that
a full long-book TTS, chapter semantics, phonetic frontend, OCR, iPhone app or
speech quality is complete. This module does not mutate or execute G.
