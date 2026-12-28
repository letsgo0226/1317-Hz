#!/bin/sh
set -eu
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
"$LEAN" --version
"$LEAN" -DwarningAsError=true OmniSafety.lean
