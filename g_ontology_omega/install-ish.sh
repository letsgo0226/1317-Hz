#!/bin/sh
set -eu
umask 077
manifest=18f6f288db9b70d08a97487598a8b2b01e4318d8e5cb5f943e66c4a3572c879e
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then apk add --no-cache python3 ca-certificates; fi
python3 -c 'import ssl,sqlite3; assert ssl.create_default_context().get_ca_certs()'
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
url="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_ontology_omega"
if [ "${2:-}" = --local ]; then [ "$#" -eq 3 ]; src="$3"; cp "$src/SHA256SUMS" "$t/SHA256SUMS"
else [ "$#" -eq 1 ]; wget -T 30 -O "$t/SHA256SUMS" "$url/SHA256SUMS"; fi
echo "$manifest  $t/SHA256SUMS"|sha256sum -c -
for f in ontology_runtime.py axis_runtime.py native_semantics.py ontology_model.py coordinate_transformer.py computational_conjugacy.py information_provenance.py G 1317-Hz.sh G-chat.py G-web.py locale_tools.py multilingual_web.py multilingual.py online.py migrate.py update-ish.sh uninstall-ish.sh dialogue_engine.py tensor_codec.py coordinate_system.py axis_registry.py cross_axis_operators.py bootstrap.tm.json bootstrap.py network_interface.py memory_interface.py safety_gate.py; do
 if [ "${2:-}" = --local ]; then cp "$src/$f" "$t/$f"; else wget -T 30 -O "$t/$f" "$url/$f"; fi
done
(cd "$t";sha256sum -c SHA256SUMS)
python3 -I "$t/ontology_runtime.py" --selftest
python3 -I "$t/migrate.py" "$t" "$c" "$manifest"
