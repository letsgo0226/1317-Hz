#!/bin/sh
# Reproduce supplemental real left-limit theorems using the pinned Mathlib checkout.
set -eu
root="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
mathlib="${MATHLIB_DIR:?Set MATHLIB_DIR to an isolated Mathlib v4.19.0 checkout}"
mathlib="$(CDPATH= cd -- "$mathlib" && pwd)"
test "$(git -C "$mathlib" rev-parse HEAD)" = c44e0c8ee63ca166450922a373c7409c5d26b00b
test "$(cat "$mathlib/lean-toolchain")" = leanprover/lean4:v4.19.0
cd "$mathlib"
git rev-parse HEAD
lake env lean --version
lake env lean "$root/AnalyticModel.lean"
