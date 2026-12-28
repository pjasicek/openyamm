#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
bash "$S/run.sh" trim clips collar measure study a3 scan check live trace gait holes look
test "$(wc -l < "$D/contacts.tsv")" -eq 1
awk 'NR>1 && $6>0 {exit 1}' "$D/strap.tsv"
mkdir -p "$D/a3"
cp "$D"/*.txt "$D"/*.tsv "$D/look.png" "$D/a3/"
bash "$S/run.sh" views uv
