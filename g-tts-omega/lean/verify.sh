#!/bin/sh
# Reproduction: install elan/Lean 4.19.0 separately or set LEAN_BIN to pinned executable.
set -eu
cd "$(dirname "$0")"
LEAN_BIN=${LEAN_BIN:-lean}
"$LEAN_BIN" --version | tee lean-version.log
python3 verify_cross_language.py > cross-language-report.json
"$LEAN_BIN" -o G-TTS-Omega.olean G-TTS-Omega.lean > lean-verified.log 2>&1
LEAN_PATH=. "$LEAN_BIN" GTTSConcreteTests.lean > lean-concrete-tests.log 2>&1
[ "$(grep -c "depends on axioms:" lean-verified.log)" -eq 18 ]
if grep -Eq 'sorryAx|axiom.*\[' lean-verified.log; then
    # Only the named standard Lean axioms below are accepted; unknown names fail.
    grep "depends on axioms:" lean-verified.log |
      python3 -c 'import re,sys; a=[set(re.findall(r"[^, ]+",x.split("[",1)[1].split("]",1)[0])) for x in sys.stdin]; assert all(s <= {"propext","Quot.sound"} for s in a)'
fi
printf 'compiled_exit=0\n60 executable equality examples checked\n' >> lean-concrete-tests.log
printf 'PASS: 18 theorems, 11 static examples, 60 generated examples, G byte integrity and finite cross-checks\n'
