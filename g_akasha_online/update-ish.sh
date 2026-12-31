#!/bin/sh
# Pin the next release with a commit and independently obtained installer SHA-256.
set -eu
umask 077
base="$HOME/.g-akasha"
if [ "${1:-}" = "--rollback" ]; then
    python3 -I - "$base" <<'PY'
import hashlib, os, pathlib, re, sys
root=pathlib.Path(sys.argv[1])
lock=root/"install.lock"
lock.mkdir()
try:
    previous=root/"previous"; current=root/"current"
    target=os.readlink(previous); old=os.readlink(current)
    if not re.fullmatch(r"releases/[0-9a-f]{40}",target): raise SystemExit("Invalid rollback target")
    p=root/target
    manifest=(p/"SHA256SUMS").read_bytes()
    if hashlib.sha256(manifest).hexdigest()!=(p/"MANIFEST.sha256").read_text().strip(): raise SystemExit("Manifest tampered")
    for line in manifest.decode().splitlines():
        h,name=line.split("  ",1)
        if "/" in name or not re.fullmatch(r"[0-9a-f]{64}",h): raise SystemExit("Invalid manifest")
        if hashlib.sha256((p/name).read_bytes()).hexdigest()!=h: raise SystemExit("Rollback file mismatch")
    if hashlib.sha256((p/"1317-Hz.sh").read_bytes()).hexdigest()!="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a": raise SystemExit("G mismatch")
    for link,dest in ((current,target),(previous,old)):
        tmp=root/(link.name+".next")
        tmp.symlink_to(dest); os.replace(tmp,link)
    print("Rollback completed. SQLite memory unchanged.")
finally:
    lock.rmdir()
PY
    exit
fi
commit="${1:-}"; checksum="${2:-}"
case "$commit" in *[!0-9a-f]*|'') exit 2;; esac
case "$checksum" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#commit}" -eq 40 ] && [ "${#checksum}" -eq 64 ] || { echo "Usage: update-ish.sh COMMIT INSTALLER_SHA256 or --rollback" >&2; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
wget -T 30 -O "$tmp/install-ish.sh" "https://raw.githubusercontent.com/letsgo0226/1317-Hz/$commit/g_akasha_online/install-ish.sh"
printf '%s  %s\n' "$checksum" "$tmp/install-ish.sh" | sha256sum -c -
sh "$tmp/install-ish.sh" "$commit"
