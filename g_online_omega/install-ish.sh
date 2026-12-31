#!/bin/sh
set -eu
umask 077
manifest=6fd457e6d4131ead510b24fc872aa56170d52e652df8ab0d05cc8d6e0e62532d
c="${1:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] || exit 2
if ! python3 -c 'import sqlite3,ssl' >/dev/null 2>&1; then apk add --no-cache python3 ca-certificates; fi
python3 -c 'import ssl,sqlite3; assert ssl.create_default_context().get_ca_certs()'
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
url="https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_online_omega"
if [ "${2:-}" = --local ]; then [ "$#" -eq 3 ]; src="$3"; cp "$src/SHA256SUMS" "$t/SHA256SUMS"
else [ "$#" -eq 1 ]; wget -T 30 -O "$t/SHA256SUMS" "$url/SHA256SUMS"; fi
echo "$manifest  $t/SHA256SUMS"|sha256sum -c -
for f in G 1317-Hz.sh G-chat.py G-web.py locale_tools.py multilingual_web.py multilingual.py online.py migrate.py update-ish.sh uninstall-ish.sh; do
 if [ "${2:-}" = --local ]; then cp "$src/$f" "$t/$f"; else wget -T 30 -O "$t/$f" "$url/$f"; fi
done
(cd "$t";sha256sum -c SHA256SUMS)
python3 -I "$t/migrate.py" "$t" "$c" "$manifest"
