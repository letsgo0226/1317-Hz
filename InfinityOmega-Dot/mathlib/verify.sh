#!/bin/sh
set -eu
P="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
B="$(mktemp -d)"
trap 'rm -rf "$B"' EXIT HUP INT TERM
cd "${MATHLIB_DIR:?Set MATHLIB_DIR to the pinned Mathlib checkout}"
test "$(git rev-parse HEAD)" = f897ebcf72cd16f89ab4577d0c826cd14afaafc7
lake env lean --version
lake env lean --root="$P" -DwarningAsError=true -o "$B/InfinityLimits.olean" "$P/InfinityLimits.lean"
for f in BidirectionalRegularization ConstantExpansion CommonLimit; do
  lake env sh -c 'export LEAN_PATH="$1:$LEAN_PATH"; lean --root="$2" -DwarningAsError=true "$2/$3.lean"' _ "$B" "$P" "$f"
done
