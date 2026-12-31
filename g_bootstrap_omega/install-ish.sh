#!/bin/sh
set -eu
umask 077
MANIFEST=23b4f424a326074da11fd0c8082c74bbc2b8da5510ab01e0ea1a9a5d8151c7db
A_COMMIT=18814098d96e9889893d6a67dd753a77bda8d2bb
A_INSTALL=8c94843bf1ddafc99f0e3cfbcef45c92eb30bdc98b3023a62a6484f1a4a024e7
A_MANIFEST=e8af129646958b95977c30fc363c7ea91fcf804ea98aa1d6c5aa41498fb3053d
G_SHA=94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then
    command -v apk >/dev/null || exit 1
    apk add python3 ca-certificates
fi
python3 -c 'import sqlite3,ssl; assert ssl.create_default_context().get_ca_certs()'
root="$HOME/.g-bootstrap"
[ ! -L "$root" ] || exit 1
mkdir -p "$root"
[ ! -L "$root/releases" ] || exit 1
mkdir -p "$root/releases"
mkdir "$root/install.lock" || exit 1
stage=
cleanup(){ [ -z "$stage" ] || rm -rf "$stage"; rmdir "$root/install.lock"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
stage=$(mktemp -d "$root/.stage.XXXXXXXX")
url="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_bootstrap_omega"
if [ "${2:-}" = "--local" ]; then
    [ "$#" -eq 3 ] || exit 2
    src="$3"
    cp "$src/SHA256SUMS" "$stage/SHA256SUMS"
else
    [ "$#" -eq 1 ] || exit 2
    wget -T 30 -O "$stage/SHA256SUMS" "$url/SHA256SUMS"
fi
printf '%s  %s\n' "$MANIFEST" "$stage/SHA256SUMS" | sha256sum -c -
for f in bootstrap.py bootstrap.tm.json capsule.sh bootstrap_specification.md README-iSH.md update-ish.sh; do
    if [ "${2:-}" = "--local" ]; then cp "$src/$f" "$stage/$f"
    else wget -T 30 -O "$stage/$f" "$url/$f"; fi
done
(cd "$stage"; sha256sum -c SHA256SUMS)
# The embedded immutable seed is actually re-created and verified; not fetched from Akasha.
sh "$stage/capsule.sh" quine > "$stage/1317-Hz.sh"
[ "$(wc -c < "$stage/1317-Hz.sh")" -eq 1317 ]
printf '%s  %s\n' "$G_SHA" "$stage/1317-Hz.sh" | sha256sum -c -
a="$HOME/.g-akasha/current"
if [ -e "$a" ] || [ -L "$a" ]; then
    [ -f "$a/SHA256SUMS" ] || { echo "Unrecognized existing Akasha; preserved." >&2; exit 1; }
    printf '%s  %s\n' "$A_MANIFEST" "$a/SHA256SUMS" | sha256sum -c -
    [ -f "$HOME/G" ] && [ ! -L "$HOME/G" ] && cmp -s "$HOME/G" "$a/G" || { echo "Unrecognized existing launcher; preserved." >&2; exit 1; }
else
    # A local verification fixture cannot silently invoke the network.
    [ "${2:-}" != "--local" ] || { echo "Local test requires existing verified Akasha fixture." >&2; exit 1; }
    wget -T 30 -O "$stage/akasha-install.sh" "https://raw.githubusercontent.com/letsgo0226/1317-Hz/$A_COMMIT/g_akasha_online/install-ish.sh"
    printf '%s  %s\n' "$A_INSTALL" "$stage/akasha-install.sh" | sha256sum -c -
    sh "$stage/akasha-install.sh" "$A_COMMIT"
    rm "$stage/akasha-install.sh"
fi
# No access to SQLite or conversation content; verify code-only Akasha manifest.
python3 -I "$stage/bootstrap.py" --checkpoint "$stage/.verified" --steps 7 --akasha-dir "$a" > "$stage/.report"
python3 -I - "$root" "$stage" "$c" <<'PY'
import os,pathlib,re,sys
root,stage,c=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),sys.argv[3]
target="releases/"+c; dest=root/target; cur=root/"current"; chk=root/"checkpoint.json"
if dest.is_symlink() or chk.is_symlink() or (cur.exists() and not cur.is_symlink()): raise SystemExit("Unrecognized existing path; preserved.")
if cur.is_symlink() and not re.fullmatch(r"releases/[0-9a-f]{40}",os.readlink(cur)): raise SystemExit("Unrecognized version pointer.")
# Keep verification results in release and seed checkpoint only if absent.
if dest.exists():
    for p in stage.iterdir():
        if (dest/p.name).is_symlink() or not (dest/p.name).is_file() or (dest/p.name).read_bytes()!=p.read_bytes():
            raise SystemExit("Existing release differs; preserved.")
else: os.rename(stage,dest)
if not chk.exists():
    with chk.open("xb") as f: f.write((dest/".verified").read_bytes())
if not cur.is_symlink() or os.readlink(cur)!=target:
    t=root/"current.next"; t.symlink_to(target); os.replace(t,cur)
print("G–BOOTSTRAP–Ω verified. Launch ~/G; prior private memory unchanged.")
PY
