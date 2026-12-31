#!/bin/sh
set -eu
umask 077
M=36e53d54c96c081b5838868eec5dc7665b3c7c7fc3818239a6d9ecdc9881a0ca
A=18814098d96e9889893d6a67dd753a77bda8d2bb
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then
    command -v apk >/dev/null || exit 1
    apk add python3 ca-certificates
fi
python3 -c 'import sqlite3,ssl; assert ssl.create_default_context().get_ca_certs()'
r="$HOME/.g-akasha-multi"; [ ! -L "$r" ] || exit 1
mkdir -p "$r"; [ ! -L "$r/releases" ] || exit 1
mkdir -p "$r/releases"; mkdir "$r/install.lock" || exit 1
s=
cleanup(){ [ -z "$s" ] || rm -rf "$s"; rmdir "$r/install.lock"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
s=$(mktemp -d "$r/.stage.XXXXXXXX")
u="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_akasha_multilingual"
a="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$A"
for f in SHA256SUMS G-multi locale_tools.py multilingual.py multilingual_web.py README-iSH.md G-chat.py G-web.py 1317-Hz.sh; do
    if [ "${2:-}" = "--local" ]; then [ "$#" -eq 3 ]; cp "$3/$f" "$s/$f"
    else
        [ "$#" -eq 1 ]
        case "$f" in
          G-chat.py|G-web.py) wget -T 30 -O "$s/$f" "$a/g_akasha_online/$f";;
          1317-Hz.sh) wget -T 30 -O "$s/$f" "$a/$f";;
          *) wget -T 30 -O "$s/$f" "$u/$f";;
        esac
    fi
    if [ "$f" = SHA256SUMS ]; then printf '%s  %s\n' "$M" "$s/$f" | sha256sum -c -;fi
done
(cd "$s";sha256sum -c SHA256SUMS)
[ "$(wc -c <"$s/1317-Hz.sh")" -eq 1317 ]
sh "$s/1317-Hz.sh" quine >"$s/.q";cmp "$s/.q" "$s/1317-Hz.sh"
sh "$s/1317-Hz.sh" decode "$(sh "$s/1317-Hz.sh" self)" >"$s/.d";cmp "$s/.d" "$s/1317-Hz.sh"
rm "$s/.q" "$s/.d"
[ "$(sh "$s/1317-Hz.sh" omega)" = True ]
chmod 700 "$s/G-multi"
python3 -I - "$r" "$s" "$c" <<'PY'
import os,pathlib,re,sys
root,stage,c=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),sys.argv[3]
launch=root.parent/"G-multi";cur=root/"current";target="releases/"+c;dest=root/target
if launch.is_symlink() or (launch.exists() and (not launch.is_file() or launch.read_bytes()!=(stage/"G-multi").read_bytes())):
    raise SystemExit("Existing G-multi not recognized; preserved")
if dest.is_symlink() or (cur.exists() and not cur.is_symlink()):raise SystemExit("Existing path not recognized")
if cur.is_symlink() and not re.fullmatch(r"releases/[0-9a-f]{40}",os.readlink(cur)):raise SystemExit("Unknown pointer")
if dest.exists():
    for p in stage.iterdir():
        q=dest/p.name
        if q.is_symlink() or not q.is_file() or p.read_bytes()!=q.read_bytes():raise SystemExit("Existing release mismatch")
else:os.rename(stage,dest)
if not launch.exists():
    tmp=root/".launcher.next"
    with tmp.open("xb") as f:f.write((dest/"G-multi").read_bytes())
    tmp.chmod(0o700);os.replace(tmp,launch)
if not cur.is_symlink() or os.readlink(cur)!=target:
    tmp=root/"current.next";tmp.symlink_to(target);os.replace(tmp,cur)
print("Installed multilingual launcher: ~/G-multi (Online). Previous ~/G and SQLite untouched.")
PY
