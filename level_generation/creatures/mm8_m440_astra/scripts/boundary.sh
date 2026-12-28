#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
python3 "$S/private.py" level0 level1 level2 level3 old_level0 old_level1 old_level2 old_level3
python3 "$S/boundary.py"
