#!/bin/sh
set -eu
cd "$HOME/.g-dialogue/current"
[ -f .manifest-pin ] && [ ! -L .manifest-pin ]
printf '%s  SHA256SUMS\n' "$(cat .manifest-pin)" | sha256sum -c - >/dev/null
sha256sum -c SHA256SUMS >/dev/null
exec python3 -IB activate.py --rollback
