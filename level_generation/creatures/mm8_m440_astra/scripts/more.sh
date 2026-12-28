#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
O="$(dirname "$S")/review/stopB2"
python3 "$S/secondary.py" > "$O/skin_bins.txt"
