#!/bin/sh
set -eu
P="$1"
B="$2"
export HOME=$(mktemp -d)
trap 'rm -rf "$HOME"' EXIT
mkdir "$HOME/.g-online"
printf '%s\n' '{"online":false,"automatic":false,"lang":"auto","legacy":false}' > "$HOME/.g-online/settings.json"
printf '#!/bin/sh\necho legacy\n' > "$HOME/G"
gsha=$(sha256sum "$HOME/G")
python3 - <<'PY'
import sqlite3,pathlib
p=pathlib.Path.home()/".g-online/memory.sqlite3"
with sqlite3.connect(p) as db:
 db.execute("CREATE TABLE notes(id INTEGER PRIMARY KEY,body TEXT NOT NULL,source TEXT NOT NULL,status TEXT NOT NULL,created INTEGER NOT NULL,UNIQUE(body,source,status))")
 db.execute("INSERT INTO notes VALUES(1,'synthetic retained note','LOCAL_USER_NOTE','USER_PROVIDED_UNVERIFIED',1)")
PY
printf '#!/bin/sh\necho unrelated\n' > "$HOME/G-dialogue"
before=$(sha256sum "$HOME/G-dialogue")
if sh "$P/install-ish.sh" aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --local "$P/runtime" "$B" > "$HOME/reject.log" 2>&1; then echo "Unexpected launcher overwrite"; exit 1; fi
[ "$(sha256sum "$HOME/G-dialogue")" = "$before" ]
rm "$HOME/G-dialogue" # synthetic test fixture only
sh "$P/install-ish.sh" aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --local "$P/runtime" "$B"
sh "$HOME/G-dialogue" --selftest
printf '/memory synthetic\n請計算三分之一加五分之二。\n再乘以三。\n/stop\n' | sh "$HOME/G-dialogue" > "$HOME/session.log"
grep -q 'synthetic retained note' "$HOME/session.log"
grep -q '11/15' "$HOME/session.log"
grep -q '11/5' "$HOME/session.log"
[ "$(sha256sum "$HOME/G")" = "$gsha" ]
sh "$P/install-ish.sh" bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb --local "$P/runtime" "$B"
[ "$(readlink "$HOME/.g-dialogue/current")" = releases/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb ]
sh "$HOME/.g-dialogue/current/rollback-ish.sh"
[ "$(readlink "$HOME/.g-dialogue/current")" = releases/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa ]
[ "$(sha256sum "$HOME/G")" = "$gsha" ]
python3 - <<'PY'
import pathlib,sqlite3
p=pathlib.Path.home()/".g-online/memory.sqlite3"
with sqlite3.connect(p) as db:assert db.execute("SELECT body FROM notes WHERE id=1").fetchone()==("synthetic retained note",)
copies=list((pathlib.Path.home()/".g-dialogue/backups").glob("*/db-0.sqlite3"))
assert len(copies)==2
for p in copies:
 with sqlite3.connect(p) as db:assert db.execute("SELECT body FROM notes WHERE id=1").fetchone()==("synthetic retained note",)
print("Memory backup, upgrade and rollback PASS")
PY
sh "$P/install-ish.sh" aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --local "$P/runtime" "$B" | grep ALREADY_INSTALLED
echo "LOCAL INSTALL ACCEPTANCE PASS"
