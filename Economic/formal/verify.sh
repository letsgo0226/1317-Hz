#!/bin/sh
# Offline formal verification; Lean 4.19.0 and Python 3 are prerequisites.
set -eu
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
"$LEAN" --version | grep -F 'version 4.19.0' >/dev/null
OUT=${OUT:-.build}
mkdir -p "$OUT"
export LEAN_PATH="$OUT"
echo '94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a  core/1317-Hz.sh'|sha256sum -c -
test "$(wc -c < core/1317-Hz.sh | tr -d '[:space:]')" = 1317
sh core/1317-Hz.sh quine > "$OUT/recalled.sh"
cmp core/1317-Hz.sh "$OUT/recalled.sh"
[ "$(sh core/1317-Hz.sh omega)" = 'True' ]
sh core/1317-Hz.sh decode "$(sh core/1317-Hz.sh self)" > "$OUT/decoded.sh"
cmp core/1317-Hz.sh "$OUT/decoded.sh"
for m in G-Lingua-Omega G-Payment-Omega G-Production-Omega G-Fiscal-Omega G-Economic-Omega; do
  "$LEAN" -o "$OUT/$m.olean" "$m.lean" > "$OUT/$m.log" 2>&1 || { cat "$OUT/$m.log"; exit 1; }
done
"$LEAN" Crosscheck.lean > "$OUT/crosscheck.log" 2>&1 || { cat "$OUT/crosscheck.log"; exit 1; }
python3 audit.py "$OUT"
