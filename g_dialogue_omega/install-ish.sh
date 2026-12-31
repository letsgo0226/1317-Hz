#!/bin/sh
set -eu
umask 077
pin=81d0fd9330535df66c82a5b2c570ed9ef6573e0e8ab899ebef051356f2aa1188
basepin=dbcfe66721257eae9f16776d6de52085d0aab262319df20cf602b64a8c3c65a2
basecommit=f8afbd5e7ab10a45358c4e0a76b1ea0656bbb86b
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then apk add --no-cache python3 ca-certificates; fi
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
mkdir "$t/base"
url="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_dialogue_omega/runtime"
baseurl="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$basecommit/g_lang_omega/online"
get(){
 if [ "$local" = yes ]; then cp "$2/$3" "$1/$3"; else wget -T 30 -O "$1/$3" "$2/$3"; fi
}
local=no
if [ "${2:-}" = --local ];then [ "$#" -eq 4 ];local=yes;url="$3";baseurl="$4";else [ "$#" -eq 1 ];fi
get "$t" "$url" SHA256SUMS
get "$t/base" "$baseurl" SHA256SUMS
printf '%s  %s\n' "$pin" "$t/SHA256SUMS"|sha256sum -c -
printf '%s  %s\n' "$basepin" "$t/base/SHA256SUMS"|sha256sum -c -
for f in G-assist horn.py activate.py answer_engine.py assistant.py deterministic_tools.py dialogue.py knowledge.json native_subset.py network_diagnostics.py rollback-ish.sh semantic_router.py; do get "$t" "$url" "$f"; done
for f in 1317-Hz.sh G G-chat.py G-web.py axis_registry.py axis_runtime.py bootstrap.py bootstrap.tm.json computational_conjugacy.py coordinate_system.py coordinate_transformer.py cross_axis_operators.py dialogue_engine.py information_provenance.py lang_core.py lang_modules.json lang_runtime.py locale_tools.py memory_interface.py migrate.py multilingual.py multilingual_web.py native_semantics.py network_interface.py online.py ontology_model.py ontology_runtime.py safety_gate.py tensor_codec.py uninstall-ish.sh update-ish.sh; do get "$t/base" "$baseurl" "$f"; done
(cd "$t";sha256sum -c SHA256SUMS;cd base;sha256sum -c SHA256SUMS)
python3 -IB "$t/assistant.py" --selftest
python3 -IB "$t/activate.py" "$t" "$c" "$pin"
