#!/bin/sh
set -eu
umask 077
c="${1:-}"; h="${2:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
case "$h" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#c}" -eq 40 ] && [ "${#h}" -eq 64 ] || exit 2
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
trap 'exit 1' HUP INT TERM
wget -T 30 -O "$t/install.sh" "https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_bootstrap_omega/install-ish.sh"
printf '%s  %s\n' "$h" "$t/install.sh" | sha256sum -c -
sh "$t/install.sh" "$c"
