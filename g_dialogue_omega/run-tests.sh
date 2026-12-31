#!/bin/sh
set -eu
p="$1";b="$2"
t=$(mktemp -d);trap 'rm -rf "$t"' EXIT
mkdir "$t/base"
cp "$p/runtime/"* "$t/"
cp "$p/test_assistant.py" "$p/test_answer_engine.py" "$p/test_dialogue.py" "$p/test_v42_dialogues.py" "$p/evaluate_dialogue.py" "$p/evaluate_v42.py" "$p/network_probe.py" "$t/"
# Strictly copy only the 31 inherited manifest files, no extra files.
cp "$b/SHA256SUMS" "$t/base/"
while read -r hash name; do cp "$b/$name" "$t/base/$name"; done < "$b/SHA256SUMS"
(cd "$t/base";sha256sum -c SHA256SUMS)
(cd "$t";sha256sum -c SHA256SUMS;python3 -IB assistant.py --selftest; python3 -B -m unittest -v test_assistant test_answer_engine test_dialogue test_v42_dialogues; python3 -B evaluate_dialogue.py; python3 -B evaluate_v42.py
python3 -B - <<'PY'
import assistant,native_subset as n
assert n.increment('1'*4095,assistant.invoke)['bits']=='1'+'0'*4095
print('Actual native increment boundary: 4095 -> 4096 bits PASS')
PY
if [ "${NETWORK_TEST:-0}" = 1 ]; then python3 -B network_probe.py; fi)
sh "$p/test_install.sh" "$p" "$b"
