#!/bin/sh
# Offline preflight only. No installs from package repositories; no sudo.
set -eu
cd "$(dirname "$0")"
python3 -B - <<'PY'
import sys,sqlite3,resource
assert sys.version_info >= (3,10), "Python 3.10+ required"
print(sys.version.split()[0],"SQLite",sqlite3.sqlite_version)
PY
sh run.sh verify-core
