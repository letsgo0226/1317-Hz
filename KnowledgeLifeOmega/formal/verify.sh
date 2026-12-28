#!/bin/sh
set -eu
root="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
mathlib="${MATHLIB_DIR:?Set MATHLIB_DIR to pinned Mathlib checkout}"
cd "$mathlib"
test "$(git rev-parse HEAD)" = f897ebcf72cd16f89ab4577d0c826cd14afaafc7
git rev-parse HEAD
lake env lean --version
for f in Core Risks Series PriceLimit SurvivalEquivalence; do
  lake env lean -DwarningAsError=true "$root/$f.lean"
done
