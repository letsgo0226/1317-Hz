#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 core_identity.py
(cd ledger; sh run.sh)
(cd mathprod; python3 -m unittest -v; python3 production.py --g ../1317-Hz.sh --out /tmp/g-economic-anamnesis-output)
(cd upstream/G-Loop; python3 -m unittest -v; python3 loop.py; python3 loop.py snapshots sample1.json sample2.json)
python3 integrated.py
if [ -n "${LEAN:-}" ]; then (cd formal; sh verify.sh); fi
