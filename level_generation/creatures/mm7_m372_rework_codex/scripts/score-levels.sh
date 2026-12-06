#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for version in before revised; do
  python3 ../lod_repair_claude/scripts/lod_score.py "review/levels/$version" >"review/gates/$version-lod.tsv"
done
