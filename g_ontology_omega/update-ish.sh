#!/bin/sh
set -eu
umask 077
root="$HOME/.g-online"
if [ "${1:-}" = "--rollback" ]; then
    c="${2:-}"
    case "$c" in *[!0-9a-f]*|'') exit 2;; esac
    [ "$#" -eq 2 ] && [ "${#c}" -eq 40 ] || exit 2
    [ ! -L "$root" ] && [ ! -L "$root/releases" ] || exit 1
    current="$root/current"; dest="$root/releases/$c"
    [ -L "$current" ] && [ -d "$dest" ] && [ ! -L "$dest" ] || exit 1
    for d in "$current" "$dest"; do
        [ -f "$d/.manifest-pin" ] && [ ! -L "$d/.manifest-pin" ] || exit 1
        (cd "$d"; printf '%s  SHA256SUMS\n' "$(cat .manifest-pin)" | sha256sum -c -; sha256sum -c SHA256SUMS)
    done
    python3 -I "$current/migrate.py" "$dest" "$c" "$(cat "$dest/.manifest-pin")"
    echo "Rollback verified; no private memory or legacy launcher removed."
    exit
fi
c="${1:-}"; h="${2:-}"
case "$c" in *[!0-9a-f]*|'') exit 2;; esac
case "$h" in *[!0-9a-f]*|'') exit 2;; esac
[ "$#" -eq 2 ] && [ "${#c}" -eq 40 ] && [ "${#h}" -eq 64 ] || { echo "Usage: update-ish.sh COMMIT VERIFIED_INSTALLER_SHA256 | --rollback INSTALLED_COMMIT"; exit 2; }
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
trap 'exit 1' HUP INT TERM
wget -T 30 -O "$t/install-ish.sh" "https://raw.githubusercontent.com/letsgo0226/1317-Hz/$c/g_ontology_omega/install-ish.sh"
printf '%s  %s\n' "$h" "$t/install-ish.sh"|sha256sum -c -
sh "$t/install-ish.sh" "$c"
