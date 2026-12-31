#!/bin/sh
set -eu
umask 077
MANIFEST=77a4818945d5a21597e27abe1c383932a5dd364c98f13cc5a16f429b9ab83262
A=18814098d96e9889893d6a67dd753a77bda8d2bb
AH=8c94843bf1ddafc99f0e3cfbcef45c92eb30bdc98b3023a62a6484f1a4a024e7
AM=e8af129646958b95977c30fc363c7ea91fcf804ea98aa1d6c5aa41498fb3053d
G=94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then
    command -v apk >/dev/null || exit 1
    apk add python3 ca-certificates
fi
python3 -c 'import sqlite3,ssl; assert ssl.create_default_context().get_ca_certs()'
base="$HOME/.g-bootstrap"
[ ! -L "$base" ] || exit 1
root="$base/minimal"; [ ! -L "$root" ] || exit 1
mkdir -p "$root"; [ ! -L "$root/releases" ] || exit 1
mkdir -p "$root/releases"; mkdir "$root/install.lock" || exit 1
s=
cleanup(){ [ -z "$s" ] || rm -rf "$s"; rmdir "$root/install.lock"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
s=$(mktemp -d "$root/.stage.XXXXXXXX")
u="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_minimal_bootstrap_omega"
for f in SHA256SUMS bootstrap.py bootstrap.tm.json capsule.sh README-iSH.md; do
    if [ "${2:-}" = "--local" ]; then [ "$#" -eq 3 ]; cp "$3/$f" "$s/$f"
    else [ "$#" -eq 1 ]; wget -T 30 -O "$s/$f" "$u/$f"; fi
    if [ "$f" = SHA256SUMS ]; then printf '%s  %s\n' "$MANIFEST" "$s/$f" | sha256sum -c -; fi
done
(cd "$s"; sha256sum -c SHA256SUMS)
sh "$s/capsule.sh" quine >"$s/1317-Hz.sh"
[ "$(wc -c <"$s/1317-Hz.sh")" -eq 1317 ]
printf '%s  %s\n' "$G" "$s/1317-Hz.sh" | sha256sum -c -
a="$HOME/.g-akasha/current"
if [ -e "$a" ] || [ -L "$a" ]; then
    printf '%s  %s\n' "$AM" "$a/SHA256SUMS" | sha256sum -c -
    [ -f "$HOME/G" ] && [ ! -L "$HOME/G" ] && cmp -s "$HOME/G" "$a/G" || exit 1
else
    [ "${2:-}" != --local ] || { echo "Local test requires verified Akasha." >&2; exit 1; }
    mkdir "$s/a"
    ua="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$A/g_akasha_online"
    wget -T 30 -O "$s/a/install.sh" "$ua/install-ish.sh"
    printf '%s  %s\n' "$AH" "$s/a/install.sh" | sha256sum -c -
    wget -T 30 -O "$s/a/SHA256SUMS" "$ua/SHA256SUMS"
    printf '%s  %s\n' "$AM" "$s/a/SHA256SUMS" | sha256sum -c -
    for f in G G-chat.py G-web.py requirements.txt README-iSH.md update-ish.sh uninstall-ish.sh; do wget -T 30 -O "$s/a/$f" "$ua/$f"; done
    # Reuse the locally reconstructed core instead of downloading it again.
    cp "$s/1317-Hz.sh" "$s/a/1317-Hz.sh"
    (cd "$s/a"; sha256sum -c SHA256SUMS)
    sh "$s/a/install.sh" "$A" --local "$s/a"
    rm -rf "$s/a"
fi
python3 -I "$s/bootstrap.py" --akasha "$a" >"$s/.verified"
python3 -I - "$root" "$s" "$c" <<'PY'
import os,pathlib,re,sys
r,s,c=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),sys.argv[3]
target="releases/"+c; d=r/target; p=r/"current"
if d.is_symlink() or (p.exists() and not p.is_symlink()): raise SystemExit("Existing path not recognized")
if p.is_symlink() and not re.fullmatch(r"releases/[0-9a-f]{40}",os.readlink(p)): raise SystemExit("Unknown pointer")
if d.exists():
    for f in s.iterdir():
        q=d/f.name
        if q.is_symlink() or not q.is_file() or q.read_bytes()!=f.read_bytes(): raise SystemExit("Existing release mismatch")
else: os.rename(s,d)
if not p.is_symlink() or os.readlink(p)!=target:
    n=r/"current.next"; n.symlink_to(target); os.replace(n,p)
print("G–MINIMAL–BOOTSTRAP–Ω verified. ~/G; previous private memory retained.")
PY
