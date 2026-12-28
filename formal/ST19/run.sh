#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
python3 -B formal/ST19/verify.py
