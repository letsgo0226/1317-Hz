"""Bounded, source-preserving document planning for G–TTS–Ω (Python 3.10+).

This module contains no TTS engine, no network operations and no claim of
semantic/phonetic equivalence. A source snapshot supports provenance, while
UTF-8 byte intervals describe exactly what is passed to a subsequent frontend.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import stat
import subprocess
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

MAX_SOURCE = 16 * 1024 * 1024
MAX_EXTRACTED = 8 * 1024 * 1024
MAX_SEGMENTS = 100_000
MAX_EPUB_MEMBERS = 4096
MAX_EPUB_MEMBER = 4 * 1024 * 1024
MAX_EPUB_TOTAL = 32 * 1024 * 1024
MAX_ARTIFACT = 128 * 1024 * 1024
SCHEMA = "gtts-documents-1"
PUNCT = frozenset("。．！？!?；;\n")
SOURCE_FORMATS = {".txt", ".md", ".markdown", ".epub", ".pdf"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_limited(path: Path, limit: int) -> bytes:
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not a regular non-symlink file: {path}")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"input exceeds {limit} bytes: {path.name}")
    return data


def _file_signature(path: Path, max_bytes: int = MAX_ARTIFACT) -> tuple[int, str]:
    """Stream a local artifact rather than trusting filename or size."""
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not a regular non-symlink file: {path}")
    total = 0
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            total += len(chunk)
            if total > max_bytes:
                raise ValueError("artifact exceeds resource limit")
            h.update(chunk)
    return total, h.hexdigest()


def _atomic_json(path: Path, value: dict) -> None:
    # Single-writer checkpoint. Temp file is always on the destination volume.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     prefix=".checkpoint-", delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(value, f, ensure_ascii=False, sort_keys=True, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _locked_json(directory: Path, operation):
    """Single writer; never silently override a possibly-live lock."""
    p = directory / ".checkpoint.lock"
    fd = os.open(p, os.O_WRONLY | os.O_EXCL | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        os.write(fd, str(os.getpid()).encode("ascii"))
        return operation()
    finally:
        os.close(fd)
        p.unlink(missing_ok=True)


def segment_utf8(data: bytes, max_bytes: int = 480) -> list[dict]:
    """Exactly partition valid UTF-8, preferring sentence boundaries.

    No whitespace or formatting is stripped. Every interval is a contiguous
    nonempty byte slice and every slice independently decodes as UTF-8.
    Long sentences are split at character boundaries; this does *not* assert
    natural prosody at every split boundary.
    """
    if type(max_bytes) is not int or not 4 <= max_bytes <= 4096:
        raise ValueError("max_bytes must be an integer 4..4096")
    if len(data) > MAX_EXTRACTED:
        raise ValueError("extracted text exceeds resource limit")
    text = data.decode("utf-8", "strict")
    result = []
    byte_start = char_start = byte_pos = 0
    last_break_char = last_break_byte = 0
    char_pos = 0

    def emit(char_end: int, byte_end: int) -> None:
        nonlocal byte_start, char_start
        chunk = data[byte_start:byte_end]
        if not chunk or len(chunk) > max_bytes:
            raise AssertionError("internal segment boundary error")
        raw = text[char_start:char_end]
        if raw.encode("utf-8") != chunk:
            raise AssertionError("source mapping discrepancy")
        stripped = raw.strip()
        flags = []
        if not stripped:
            flags.append("whitespace-only")
        if re.match(r"^#{1,6}\s+", stripped):
            flags.append("possible-markdown-heading")
        elif re.match(r"^(?:第[一二三四五六七八九十百零0-9]+[章節編部]|Chapter\s+\d+)", stripped, re.I):
            flags.append("possible-chapter")
        if "[^" in raw or re.search(r"(?m)^\s*\d+[.)]\s", raw):
            flags.append("possible-footnote-or-list")
        result.append({"id": len(result), "start": byte_start, "end": byte_end,
                       "sha256": sha256(chunk), "flags": flags})
        if len(result) > MAX_SEGMENTS:
            raise ValueError("segment count exceeds resource limit")
        byte_start, char_start = byte_end, char_end

    for ch in text:
        encoded_len = len(ch.encode("utf-8"))
        # We know byte_pos - byte_start <= max_bytes before each iteration.
        if byte_pos + encoded_len - byte_start > max_bytes:
            # Prefer break only if the post-break suffix fits the new character.
            if (last_break_byte > byte_start and
                    byte_pos + encoded_len - last_break_byte <= max_bytes):
                emit(last_break_char, last_break_byte)
            else:
                emit(char_pos, byte_pos)
        byte_pos += encoded_len
        char_pos += 1
        if ch in PUNCT:
            last_break_char, last_break_byte = char_pos, byte_pos
            # Commit early at the end of an actual paragraph. Short sentences
            # otherwise stay together until the byte limit, avoiding tiny clips.
            if ch == "\n" and char_pos > 1 and text[char_pos-2] == "\n":
                emit(char_pos, byte_pos)
    if byte_pos > byte_start:
        emit(char_pos, byte_pos)
    return result


def _xml(data: bytes):
    # Python's XML parsers do not fetch external entities by default; reject
    # declarations altogether for this bounded EPUB subset.
    if re.search(br"<!\s*(?:DOCTYPE|ENTITY)\b", data, re.I):
        raise ValueError("DOCTYPE/ENTITY declarations are outside supported EPUB subset")
    return ElementTree.fromstring(data)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _epub_path(base: str, href: str) -> str:
    u = urlsplit(href)
    if u.scheme or u.netloc or u.query or u.fragment:
        raise ValueError("external/qualified EPUB reference unsupported")
    name = unquote(u.path)
    if not name or name.startswith("/") or "\\" in name or "\x00" in name:
        raise ValueError("invalid EPUB reference")
    p = posixpath.normpath(posixpath.join(posixpath.dirname(base), name))
    if p == ".." or p.startswith("../") or p.startswith("/"):
        raise ValueError("EPUB reference escapes archive root")
    return p


class _VisibleHTML(HTMLParser):
    """Simple text extraction (no CSS layout or script, no OCR)."""
    BLOCK = {"p", "div", "br", "section", "li", "blockquote", "h1", "h2",
             "h3", "h4", "h5", "h6", "tr", "table", "ul", "ol", "article"}
    HIDDEN = {"script", "style", "head"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden: list[str] = []
        self.parts: list[str] = []
    def handle_starttag(self, tag, attrs):
        if tag in self.HIDDEN:
            self.hidden.append(tag)
        elif not self.hidden and tag in self.BLOCK:
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if self.hidden:
            if self.hidden[-1] == tag:
                self.hidden.pop()
        elif tag in self.BLOCK:
            self.parts.append("\n")
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)
    def visible_text(self):
        return "".join(self.parts).strip()


def _extract_epub(path: Path) -> tuple[bytes, dict]:
    total = 0
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        if len(infos) > MAX_EPUB_MEMBERS:
            raise ValueError("too many EPUB members")
        entries = {}
        for info in infos:
            name = info.filename
            if (name in entries or name.startswith("/") or "\\" in name or
                    ".." in name.split("/") or "\x00" in name):
                raise ValueError("invalid or duplicate EPUB archive member")
            if stat.S_ISLNK(info.external_attr >> 16):
                raise ValueError("symlinks not permitted in EPUB archive")
            if info.flag_bits & 1:
                raise ValueError("encrypted EPUB member unsupported")
            if info.file_size > MAX_EPUB_MEMBER:
                raise ValueError("EPUB member too large")
            total += info.file_size
            if total > MAX_EPUB_TOTAL:
                raise ValueError("EPUB uncompressed size exceeds limit")
            entries[name] = info
        def read(name):
            if name not in entries or entries[name].is_dir():
                raise ValueError("missing EPUB member")
            with z.open(entries[name]) as f:
                data = f.read(MAX_EPUB_MEMBER + 1)
            if len(data) > MAX_EPUB_MEMBER:
                raise ValueError("EPUB member exceeds limit")
            return data
        if "META-INF/encryption.xml" in entries:
            raise ValueError("EPUB declares encrypted content; no DRM processing")
        container = _xml(read("META-INF/container.xml"))
        roots = [x.attrib.get("full-path", "") for x in container.iter()
                 if _local(x.tag) == "rootfile"]
        if len(roots) != 1 or not roots[0]:
            raise ValueError("only single-root EPUB containers supported")
        opf_path = _epub_path("root", roots[0])
        opf = _xml(read(opf_path))
        manifest = {}
        spine = []
        for elem in opf.iter():
            tag = _local(elem.tag)
            if tag == "item":
                key = elem.attrib.get("id")
                if not key or key in manifest:
                    raise ValueError("invalid or duplicate EPUB manifest ID")
                manifest[key] = (elem.attrib.get("href", ""),
                                 elem.attrib.get("media-type", ""))
            elif tag == "itemref":
                # Preserve all spine entries including non-linear entries.
                spine.append(elem.attrib.get("idref"))
        if not spine or len(spine) > MAX_EPUB_MEMBERS:
            raise ValueError("missing or oversized EPUB spine")
        parts = []
        members = []
        output_size = 0
        for idref in spine:
            if idref not in manifest:
                raise ValueError("EPUB spine missing manifest ID")
            href, media = manifest[idref]
            if media not in {"application/xhtml+xml", "text/html"}:
                raise ValueError("non-HTML spine member unsupported")
            member = _epub_path(opf_path, href)
            raw = read(member)
            parser = _VisibleHTML()
            parser.feed(raw.decode("utf-8", "strict"))
            parser.close()
            visible = parser.visible_text().encode("utf-8")
            offset = output_size
            if parts:
                offset += 2
            output_size = offset + len(visible)
            if output_size > MAX_EXTRACTED:
                raise ValueError("EPUB extracted text exceeds limit")
            parts.append(visible)
            members.append({"path": member, "sha256": sha256(raw),
                            "derived_start": offset, "derived_end": output_size})
        return b"\n\n".join(parts), {
            "mode": "epub-spine-visible-text",
            "members": members,
            "limitations": ["UTF-8 HTML spine text only; no DRM, CSS layout, OCR, "
                            "images, math/footnote semantic reconstruction; source "
                            "binary preserved independently; derived text can omit content."]
        }


def _extract_pdf(path: Path, timeout: int = 30) -> tuple[bytes, dict]:
    # pdftotext may return imperfect reading order or no text at all.
    with tempfile.TemporaryDirectory(prefix="gtts-pdf-") as td:
        target = Path(td) / "extracted.txt"
        # Portable timeout; POSIX file-size limit where available.
        limit_fn = None
        if os.name == "posix":
            import resource
            def limit_fn():
                resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_EXTRACTED + 1, MAX_EXTRACTED + 1))
        try:
            completed = subprocess.run(
                ["pdftotext", "-layout", "-enc", "UTF-8", str(path.resolve()), str(target)],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=timeout, check=False,
                preexec_fn=limit_fn)
        except FileNotFoundError as e:
            raise ValueError("PDF support needs a local pdftotext installation") from e
        except subprocess.TimeoutExpired as e:
            raise ValueError("PDF extraction exceeded time limit") from e
        if completed.returncode:
            raise ValueError(f"PDF extraction failed, return code {completed.returncode}")
        text = _read_limited(target, MAX_EXTRACTED)
        text.decode("utf-8", "strict")
        return text, {"mode": "pdf-pdftotext-layout",
                      "limitations": ["Text layer only; no OCR; reading order, "
                                      "ligatures, formulae, footnotes and missing "
                                      "text may differ from visible pages."]}


def build_plan(source: Path | str, directory: Path | str, max_bytes: int = 480) -> dict:
    """Create NEW directory contents, never overwrite an existing plan."""
    source, directory = Path(source), Path(directory)
    suffix = source.suffix.lower()
    if suffix not in SOURCE_FORMATS:
        raise ValueError(f"unsupported source: {suffix}")
    source_data = _read_limited(source, MAX_SOURCE)
    if source.resolve() == directory.resolve():
        raise ValueError("source cannot be output directory")
    # Extraction operates on an exact snapshot, not a mutable original path.
    directory.mkdir(parents=False, exist_ok=False, mode=0o700)
    snapshot = directory / "source.bin"
    snapshot.write_bytes(source_data)
    os.chmod(snapshot, 0o600)
    try:
        if suffix in {".txt", ".md", ".markdown"}:
            extracted = source_data
            extraction = {"mode": "identity-utf8",
                          "limitations": [
                              "No automatic markdown stripping; exact UTF-8 text "
                              "including BOM, CRLF, whitespace, symbols and notes preserved. "
                              "A TTS frontend must disclose its own normalization."]}
        elif suffix == ".epub":
            extracted, extraction = _extract_epub(snapshot)
        else:
            extracted, extraction = _extract_pdf(snapshot)
        segments = segment_utf8(extracted, max_bytes)
        extracted_path = directory / "extracted.txt"
        extracted_path.write_bytes(extracted)
        os.chmod(extracted_path, 0o600)
        manifest = {"schema": SCHEMA, "source_basename": source.name,
                    "source_format": suffix, "source_bytes": len(source_data),
                    "source_sha256": sha256(source_data),
                    "extracted_bytes": len(extracted),
                    "extracted_sha256": sha256(extracted),
                    "max_segment_bytes": max_bytes, "extraction": extraction,
                    "segments": segments}
        _atomic_json(directory / "manifest.json", manifest)
        manifest_bytes = (directory / "manifest.json").read_bytes()
        _atomic_json(directory / "checkpoint.json",
                     {"schema": SCHEMA, "manifest_sha256": sha256(manifest_bytes),
                      "artifacts": {}})
        (directory / "artifacts").mkdir(mode=0o700)
        verify_plan(directory)
        return manifest
    except BaseException:
        # Preserve source and any partial files; do not recursively delete
        # user-owned material. No valid manifest means the plan is not complete.
        raise


def _load_json(path: Path, limit: int = MAX_EPUB_TOTAL) -> tuple[bytes, dict]:
    data = _read_limited(path, limit)
    value = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError("metadata must be an object")
    return data, value


def verify_plan(directory: Path | str, *, verify_artifacts: bool = True) -> dict:
    directory = Path(directory)
    manifest_bytes, manifest = _load_json(directory / "manifest.json")
    _, checkpoint = _load_json(directory / "checkpoint.json")
    if manifest.get("schema") != SCHEMA or checkpoint.get("schema") != SCHEMA:
        raise ValueError("unsupported manifest/checkpoint schema")
    if checkpoint.get("manifest_sha256") != sha256(manifest_bytes):
        raise ValueError("checkpoint/manifest identity mismatch")
    source = _read_limited(directory / "source.bin", MAX_SOURCE)
    extracted = _read_limited(directory / "extracted.txt", MAX_EXTRACTED)
    if (len(source), sha256(source)) != (manifest["source_bytes"], manifest["source_sha256"]):
        raise ValueError("source snapshot integrity mismatch")
    if (len(extracted), sha256(extracted)) != (manifest["extracted_bytes"], manifest["extracted_sha256"]):
        raise ValueError("extracted text integrity mismatch")
    if manifest["extraction"]["mode"] == "identity-utf8" and extracted != source:
        raise ValueError("identity extraction altered source bytes")
    # Independent recomputation of the plan's segmentation and all flags.
    segments = segment_utf8(extracted, manifest["max_segment_bytes"])
    if manifest["segments"] != segments:
        raise ValueError("segment plan mismatch")
    # Explicit direct partition/coverage check (independent of recomputation).
    cursor = 0
    for s in segments:
        chunk = extracted[s["start"]:s["end"]]
        if s["start"] != cursor or not chunk:
            raise ValueError("segment coverage gap/overlap")
        chunk.decode("utf-8", "strict")
        if sha256(chunk) != s["sha256"]:
            raise ValueError("segment content mismatch")
        cursor = s["end"]
    if cursor != len(extracted):
        raise ValueError("segment coverage incomplete")
    artifacts = checkpoint.get("artifacts")
    if not isinstance(artifacts, dict):
        raise ValueError("invalid checkpoint artifacts")
    for sid, rec in artifacts.items():
        if not isinstance(sid, str) or not sid.isascii() or not sid.isdigit():
            raise ValueError("invalid checkpoint segment ID")
        n = int(sid)
        if str(n) != sid or n >= len(segments):
            raise ValueError("invalid checkpoint segment ID")
        if rec.get("segment_sha256") != segments[n]["sha256"]:
            raise ValueError("stale artifact source")
        expected = f"{n:06d}.{rec['extension']}"
        if rec["extension"] not in {"wav", "flac", "mp3", "m4a", "json"} or rec["file"] != expected:
            raise ValueError("invalid checkpoint artifact name")
        if not isinstance(rec.get("parameters"), dict):
            raise ValueError("invalid generation parameters")
        if verify_artifacts:
            p = directory / "artifacts" / expected
            if p.parent.is_symlink() or _file_signature(p) != (rec["bytes"], rec["sha256"]):
                raise ValueError("checkpoint artifact integrity mismatch")
    return {"source_sha256": sha256(source), "extracted_sha256": sha256(extracted),
            "manifest_sha256": sha256(manifest_bytes),
            "segments": len(segments), "recorded": len(artifacts),
            "pending": len(segments)-len(artifacts),
            "source_identity": manifest["extraction"]["mode"] == "identity-utf8",
            "artifact_verification": "bytes-and-sha256-only" if verify_artifacts else "not-requested",
            "empty_text": not bool(extracted.strip())}


def pending_segments(directory: Path | str) -> list[dict]:
    directory = Path(directory)
    verify_plan(directory)
    _, manifest = _load_json(directory / "manifest.json")
    _, cp = _load_json(directory / "checkpoint.json")
    return [s for s in manifest["segments"] if str(s["id"]) not in cp["artifacts"]]


def record_artifact(directory: Path | str, segment_id: int, artifact: Path | str,
                    parameters: dict) -> dict:
    """Record exact bytes from an independently generated segment.

    No overwrite, audio semantic validation, pronunciation certification, or
    arbitrary path loading. Artifact source and destination are local. The
    checkpoint only represents byte-preservation/restart status.
    """
    directory, artifact = Path(directory), Path(artifact)
    if type(segment_id) is not int or segment_id < 0:
        raise ValueError("segment id must be nonnegative integer")
    if not isinstance(parameters, dict):
        raise ValueError("generation parameters must be a JSON object")
    if len(json.dumps(parameters, allow_nan=False).encode()) > 8192:
        raise ValueError("parameters exceed limit")
    ext = artifact.suffix.lower().lstrip(".")
    if ext not in {"wav", "flac", "mp3", "m4a", "json"}:
        raise ValueError("unsupported artifact suffix")
    def op():
        verify_plan(directory)
        _, manifest = _load_json(directory / "manifest.json")
        _, cp = _load_json(directory / "checkpoint.json")
        segments = manifest["segments"]
        if segment_id >= len(segments):
            raise ValueError("unknown segment")
        n = str(segment_id)
        if n in cp["artifacts"]:
            raise ValueError("segment already recorded; no overwrite")
        expected = f"{segment_id:06d}.{ext}"
        target = directory / "artifacts" / expected
        if target.parent.is_symlink() or not target.parent.is_dir():
            raise ValueError("invalid artifacts directory")
        data = _read_limited(artifact, MAX_ARTIFACT)
        if not data:
            raise ValueError("empty artifact")
        if artifact.resolve() != target.resolve():
            with target.open("xb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        # If a prior interrupted transaction left the exact expected artifact,
        # it can be recorded by explicitly naming it as the input artifact.
        if _file_signature(target) != (len(data), sha256(data)):
            raise ValueError("artifact copy mismatch")
        rec = {"file": expected, "extension": ext, "bytes": len(data),
               "sha256": sha256(data), "segment_sha256": segments[segment_id]["sha256"],
               "parameters": parameters}
        cp["artifacts"][n] = rec
        _atomic_json(directory / "checkpoint.json", cp)
        verify_plan(directory)
        return rec
    return _locked_json(directory, op)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    p = cmds.add_parser("plan"); p.add_argument("source", type=Path)
    p.add_argument("directory", type=Path); p.add_argument("--max-bytes", type=int, default=480)
    p = cmds.add_parser("verify"); p.add_argument("directory", type=Path)
    p = cmds.add_parser("pending"); p.add_argument("directory", type=Path)
    p = cmds.add_parser("record"); p.add_argument("directory", type=Path)
    p.add_argument("segment_id", type=int); p.add_argument("artifact", type=Path)
    p.add_argument("--parameters-json", default="{}")
    args = parser.parse_args()
    try:
        if args.command == "plan":
            build_plan(args.source, args.directory, args.max_bytes)
            result = verify_plan(args.directory)
        elif args.command == "verify":
            result = verify_plan(args.directory)
        elif args.command == "pending":
            result = pending_segments(args.directory)
        else:
            result = record_artifact(args.directory, args.segment_id, args.artifact,
                                     json.loads(args.parameters_json))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile,
            ElementTree.ParseError, subprocess.SubprocessError) as e:
        parser.exit(2, f"gtts-documents: {e}\n")


if __name__ == "__main__":
    raise SystemExit(main())
