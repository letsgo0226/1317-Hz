# G–Lingua OCR / reconstruction research module (offline v0.1)

This is a conservative, bounded candidate generator, not an exact OCR system. Python 3, PyMuPDF, Tesseract and local fonts; Pillow is needed for synthetic tests. Pin the actual environment for reexecution; PyMuPDF is AGPL/commercial dual licensed, Tesseract Apache 2.0, fonts have separate licenses. This repo does **not** redistribute Python packages, executables or OCR traineddata. Review redistribution terms before public submission. No private files, cloud OCR, paid APIs or telemetry used.

## CLI

```sh
python3 lingua_ocr.py synthetic.pdf --ocr --lang eng --reverify --out new-output
python3 lingua_ocr.py synthetic.pdf --ocr --lang eng --reverify --prefer-visual --start 4 --end 4 --out candidate-revision
python3 test_ocr.py -v
python3 test_ocr.py benchmark new-benchmark-directory
python3 finite_dirichlet.py
```

The new output directory contains `text.txt` (UTF-8 pages separated by form feed), `text.md` (page headings are wrapper metadata), `analysis.json` and `searchable-candidate.pdf`, **not a replacement** for the source. The SHA-256 of the input is compared before/after. `analysis.json` retains source raw native text and native text regions, primary and optional secondary OCR words/regions, box coordinates in page points (visual for rotated pages), scores, alternate candidates and review flags. Native candidates on conflicts are preserved by default; `--prefer-visual` requires `--reverify` and picks a provisional visual alternative only if one overlapping visual region scores >=70 and the second Tesseract page segmentation agrees. Conflicts never become verified. `--lang auto` chooses installed language models, **not** automatic language identification. Requested missing models are rejected. OCR scores are uncalibrated. PSM3 and PSM6 are different configurations of one engine, not independent engines; no cross-engine claim.

PDF derivative uses the original page raster at chosen DPI plus an invisible text layer; it has separate readback pixel hash and text extraction tests. Unsupported fonts are reported instead of deliberate substitutions. Rasterization loses original vector/structure/annotation semantics; keep the source. The PDF text layer candidate may have inaccurate OCR. Mixed native/image overlap and reading order use coordinate heuristics; columns, handwriting, ancient glyphs, vertical and RTL text, superscripts and math are not reliably reconstructed. In rotated pages native text is retained in JSON but excluded from coordinate merge. There is no inferred missing text, semantic editing, translation or spelling correction. Character sequences are retained as returned by PDF/engine, not normalized (normalization is only for benchmark comparison). No Unicode normalization is universally reversible; é and é differ bytewise. UTF-8 encoding works for valid Unicode scalar sequences; invalid data fails instead of silent conversion.

## Limits and privacy

Local files only. Maximum input 100 MiB, pages 120, DPI 120–300, 14 million pixels/page, 150 million pixels across job, elapsed budget checked before each page (up to two 45-second bounded OCR subprocesses). No external service, logs should remain private for private input. Use normal OS sandboxing for untrusted PDFs. Preserve original files; the `--out` directory must not already exist. No password handling, encryption bypass, device access or publishing.

## Evaluation

`test_ocr.py` creates original synthetic six-page fixtures: native text, scanned English, native header+scan, mismatched invisible text layer, mixed English/Traditional Chinese/Greek symbolic native text, and blurred English. Compare the exact known truth to all candidates using whitespace-normalized Unicode code-point edit distance CER and whitespace token WER. These are not general linguistic word segmentation metrics; they supplement raw equality. Review all unresolved candidate flags. Explicit visual-preference correction of page 4 demonstrates an **available** candidate, not a universal preference rule. The same low-information raster can be produced from distinct originals (threshold counterexample). A finite exact Dirichlet polynomial coefficient mapping retains selected bytes, but cannot recover lost information; experiment compares with trivial prefix-integer map, neither corrects the deliberately wrong candidate.

## ST mapping

ST02/03/04/05/07/10/12 and portions of ST06/08/09/11/19/20/21/22/23 are implemented/tested on finite synthetic scope. Multilingual native text retention is tested; only English OCR model available. No calibrated independent multi-engine benchmark, robust advanced layout, complex glyph recovery, actual long-book verification, or 100%-OCR claim. A Lean theorem about encoding or image injectivity must not be substituted for validation of this implementation. Native and OCR are both only sources of evidence. See benchmark JSON and test logs for actual results.

### Additional Traditional Chinese test

An isolated `TESSDATA_PREFIX` directory (`models/`) loads the official `tesseract-ocr/tessdata_fast` tag 4.1.0 / peeled commit `65727574dfcd264acbb0c3e07860e4e9e9b22185`, `chi_tra.traineddata`, with SHA-256 `529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b`. `python3 chinese_benchmark.py` uses one generated Traditional Chinese scan. TSV configuration-file absence in isolated `TESSDATA_PREFIX` first caused a parser failure; fixed by `-c tessedit_create_tsv=1` plus validating header schema. A separate Noto CJK TTC reverse glyph-to-code-point mismatch caused compatibility ideographs in the extracted PDF; tested CJK lines now use predefined `china-t` CID encoding. The final PDF readback must be evaluated independently against the selected text. Exactness still unproven: ground truth contains 24 non-whitespace code points, OCR inserted one extra character and changed comma punctuation; ignoring all whitespace gives CER 2/24 (8.33%), whereas whitespace-normalized CER is 17/26 due to inserted segmentation spaces. Whitespace-token WER is not suitable for CJK. Source raster and selected-text PDF extraction passed. Both unsuccessful variants have preserved private diagnostic logs. The vertical model download timed out twice; no vertical OCR result. Installed-model fallback in `--lang auto` is not a language identification model. Explicit language selection is preferred.
