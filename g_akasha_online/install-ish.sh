#!/bin/sh
set -eu
umask 077
# The caller must first verify this script with the independently published hash.
MANIFEST_SHA=e8af129646958b95977c30fc363c7ea91fcf804ea98aa1d6c5aa41498fb3053d
CORE_SHA=94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a
commit="${1:-}"
case "$commit" in *[!0-9a-f]*|'') echo "Require exact 40-character commit" >&2; exit 2;; esac
[ "${#commit}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then
    command -v apk >/dev/null || { echo "Python 3 with ssl and sqlite3 required" >&2; exit 1; }
    apk add python3 ca-certificates
fi
python3 -c 'import sqlite3,ssl; assert ssl.create_default_context().get_ca_certs()'
command -v wget >/dev/null
command -v sha256sum >/dev/null
root="$HOME/.g-akasha"
[ ! -L "$root" ] || { echo "Refusing symlink installation root" >&2; exit 1; }
mkdir -p "$root"
[ ! -L "$root/releases" ] || exit 1
mkdir -p "$root/releases"
mkdir "$root/install.lock" || { echo "Another installation active or stale lock" >&2; exit 1; }
stage=
cleanup() { [ -z "$stage" ] || rm -rf "$stage"; rmdir "$root/install.lock"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
stage=$(mktemp -d "$root/.stage.XXXXXXXX")
url="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$commit"
# Local package option is also verified against the pinned manifest (offline test/installation).
if [ "${2:-}" = "--local" ]; then
    src="${3:?Verified local package directory required}"
    cp "$src/SHA256SUMS" "$stage/SHA256SUMS"
else
    [ "$#" -eq 1 ] || exit 2
    wget -T 30 -O "$stage/SHA256SUMS" "$url/g_akasha_online/SHA256SUMS"
fi
printf '%s  %s\n' "$MANIFEST_SHA" "$stage/SHA256SUMS" | sha256sum -c -
for f in G G-chat.py G-web.py requirements.txt README-iSH.md update-ish.sh uninstall-ish.sh 1317-Hz.sh; do
    if [ "${2:-}" = "--local" ]; then cp "$src/$f" "$stage/$f"
    elif [ "$f" = 1317-Hz.sh ]; then wget -T 30 -O "$stage/$f" "$url/$f"
    else wget -T 30 -O "$stage/$f" "$url/g_akasha_online/$f"
    fi
done
(cd "$stage"; sha256sum -c SHA256SUMS)
[ "$(wc -c < "$stage/1317-Hz.sh" | tr -d ' ')" = 1317 ]
printf '%s  %s\n' "$CORE_SHA" "$stage/1317-Hz.sh" | sha256sum -c -
sh "$stage/1317-Hz.sh" quine > "$stage/.quine"
cmp "$stage/1317-Hz.sh" "$stage/.quine"
sh "$stage/1317-Hz.sh" decode "$(sh "$stage/1317-Hz.sh" self)" > "$stage/.codec"
cmp "$stage/1317-Hz.sh" "$stage/.codec"
[ "$(sh "$stage/1317-Hz.sh" omega)" = True ]
rm "$stage/.quine" "$stage/.codec"
printf '%s\n' "$MANIFEST_SHA" > "$stage/MANIFEST.sha256"
chmod 700 "$stage/G" "$stage/update-ish.sh" "$stage/uninstall-ish.sh"
python3 -I - "$root" "$stage" "$commit" <<'PY'
import hashlib, os, pathlib, re, shutil, sys
root, stage, commit = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
launcher=root.parent/"G"; current=root/"current"; previous=root/"previous"
if launcher.is_symlink() or (launcher.exists() and (not launcher.is_file() or launcher.read_bytes()!=(stage/"G").read_bytes())):
    raise SystemExit("Existing ~/G not recognized; preserved.")
if any(p.exists() and not p.is_symlink() for p in (current, previous)):
    raise SystemExit("Existing install pointer not recognized; preserved.")
old=os.readlink(current) if current.is_symlink() else None
if old and not re.fullmatch(r"releases/[0-9a-f]{40}",old): raise SystemExit("Invalid existing pointer")
target="releases/"+commit; dest=root/target
if dest.is_symlink(): raise SystemExit("Release symlink refused")
if dest.exists():
    for p in stage.iterdir():
        q=dest/p.name
        if q.is_symlink() or not q.is_file() or p.read_bytes()!=q.read_bytes():
            raise SystemExit("Existing release mismatch; preserved.")
else:
    # Copy into immutable candidate before activation. Existing SQLite is outside releases.
    os.rename(stage,dest)
if old and old!=target:
    temp=root/"previous.next"
    temp.symlink_to(old); os.replace(temp,previous)
if not launcher.exists():
    temp=root/".launcher.next"
    with temp.open("xb") as f: f.write((dest/"G").read_bytes())
    temp.chmod(0o700); os.replace(temp,launcher)
if old!=target:
    temp=root/"current.next"; temp.symlink_to(target); os.replace(temp,current)
print("Installed verified release "+commit+". Run ~/G. Existing SQLite unchanged.")
PY
