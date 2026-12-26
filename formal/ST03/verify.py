#!/usr/bin/env python3
"""Public ST03 fail-closed verification for this exact G.lean snapshot."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
G = ROOT.parent.parent / "1317-Hz.sh"
LEAN = ROOT / "G-Omega-Omega-01-Fix(2).lean"
PUBLIC_COMMIT = "1d50693ddcd18797c26ab74126e11f1e3708beb0"
G_HASH = "94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
LEAN_HASH = "971f483151675a9db11158ade3a4a54fb27a631460b34ccca281f2132c378b9e"
TOOLCHAIN = "leanprover/lean4:v4.38.0-rc2"
MATHLIB = "3b556f815b813d7d43e156c4ffc2c07abb413ce0"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
NAMESPACE = "CosmicLoveOmega."
MARKER = "G_OMEGA_ST03_AXIOM_AUDIT_START"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def inspection():
    g, lean = G.read_bytes(), LEAN.read_bytes()
    require(len(g) == 1317 and sha(g) == G_HASH, "Original G byte size or SHA-256 mismatch")
    require(sha(lean) == LEAN_HASH and len(lean) == 13755, "Lean snapshot mismatch")
    match = re.findall(rb'def G : String := r###"(.*?)"###', lean, flags=re.S)
    require(len(match) == 1 and match[0] == g, "Embedded G does not match the canonical G")
    s = lean.decode("utf-8")
    names = re.findall(r"(?m)^theorem\s+([A-Za-z_][A-Za-z_0-9]*)\b", s)
    require(len(names) == 34 and len(set(names)) == 34, "Unexpected theorem inventory")
    return {
        "source_g_bytes": len(g), "source_g_sha256": sha(g),
        "lean_source_bytes": len(lean), "lean_source_sha256": sha(lean),
        "embedded_g_matches": True, "public_source_commit": PUBLIC_COMMIT,
        "theorem_declarations": [NAMESPACE + n for n in names],
        "lexical_sorry_admit_hits": re.findall(r"\b(?:sorry|admit)\b", s),
        "target_lean_toolchain": TOOLCHAIN, "target_mathlib_commit": MATHLIB,
    }

def run(cmd, cwd, log):
    f = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log.write_bytes(f.stdout)
    sys.stdout.buffer.write(f.stdout)
    sys.stdout.flush()
    require(f.returncode == 0, f"{cmd[0]} failed (exit {f.returncode}); see {log.name}")
    return f.stdout.decode("utf-8", errors="replace")

def gitcheck(p, revision):
    def git(*a):
        return subprocess.check_output(["git", "-C", str(p), *a],
                                       stderr=subprocess.STDOUT, text=True).strip()
    require(git("rev-parse", "HEAD") == revision, f"Wrong revision: {p.name}")
    require(not git("status", "--porcelain", "--untracked-files=no"),
            f"Tracked dependency changed: {p.name}")

def parse_audit(log, names):
    require(MARKER in log, "Axiom audit marker missing")
    tail = log.split(MARKER, 1)[1]
    out = {}
    for name in names:
        pat = re.escape("'" + name + "'") + r"\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])"
        matches = list(re.finditer(pat, tail))
        require(len(matches) == 1, f"Missing or ambiguous axiom result: {name}")
        raw = matches[0].group(1)
        axioms = [] if raw is None else [a.strip() for a in raw.split(",") if a.strip()]
        require(set(axioms) <= ALLOWED, f"Non-allowlisted axioms: {name}: {axioms}")
        out[name] = axioms
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--preflight", action="store_true")
    p.add_argument("--mathlib", type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    require(a.preflight != bool(a.mathlib), "Choose exactly one: --preflight or --mathlib")
    out = a.out.resolve()
    # Never mix evidence from separate runs or overwrite a previous run.
    out.mkdir(parents=True, exist_ok=True)
    require(not any(out.iterdir()), "Evidence directory must be empty")
    result = {"status": "FAILED", "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "platform": platform.platform(), "mode": "static" if a.preflight else "compile",
              "compile_executed": False, "axiom_audit_passed": False}
    try:
        result.update(inspection())
        require(not result["lexical_sorry_admit_hits"], "Literal sorry/admit found")
        if a.preflight:
            result["status"] = "STATIC_CHECKS_PASSED_NOT_COMPILED"
        else:
            mathlib = a.mathlib.resolve(strict=True)
            require(shutil.which("lake"), "lake unavailable; install elan first")
            gitcheck(mathlib, MATHLIB)
            require((mathlib / "lean-toolchain").read_text().strip() == TOOLCHAIN, "Wrong toolchain file")
            manifest = json.loads((mathlib / "lake-manifest.json").read_text())
            result["dependencies"] = {}
            for pkg in manifest["packages"]:
                require(pkg["type"] == "git", "Unexpected dependency type")
                path = mathlib / manifest["packagesDir"] / pkg["name"]
                gitcheck(path, pkg["rev"])
                result["dependencies"][pkg["name"]] = pkg["rev"]
            result["mathlib_manifest_sha256"] = sha((mathlib/"lake-manifest.json").read_bytes())
            version = run(["lake", "env", "lean", "--version"], mathlib, out/"lean-version.log")
            require("version 4.38.0-rc2" in version, "Unexpected Lean version")
            result["actual_lean_version"] = version.strip()
            # Work only on temporary, byte-identical copies inside the temporary working area.
            source = LEAN.read_bytes()
            with tempfile.TemporaryDirectory(prefix="gomega-lean-") as t:
                baseline = Path(t)/"G.lean"
                baseline.write_bytes(source)
                result["compile_executed"] = True
                run(["lake", "env", "lean", "-DwarningAsError=true", "--root=" + t, str(baseline)],
                    mathlib, out/"verification.log")
                result["original_compile_passed"] = True
                audit = Path(t)/"G_Audit.lean"
                audit.write_bytes(source + ("\n#eval \"" + MARKER + "\"\n" +
                         "\n".join("#print axioms " + n for n in result["theorem_declarations"]) +
                         "\n").encode())
                result["audit_source_sha256"] = sha(audit.read_bytes())
                log = run(["lake", "env", "lean", "-DwarningAsError=true", "--root=" + t, str(audit)],
                          mathlib, out/"axiom-audit.log")
                result["axioms"] = parse_audit(log, result["theorem_declarations"])
                result["axiom_audit_passed"] = True
            result["status"] = "COMPILE_AND_34_THEOREM_AXIOM_AUDIT_PASSED"
    except Exception as err:
        result["error"] = str(err)
        print(str(err), file=sys.stderr)
    finally:
        result["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        (out/"status.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
        files = sorted(x for x in out.iterdir() if x.is_file())
        (out/"SHA256SUMS").write_text("".join(f"{sha(x.read_bytes())}  {x.name}\n" for x in files))
        print(result["status"])
    return int(result["status"] == "FAILED")

if __name__ == "__main__":
    sys.exit(main())
