#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
O="$P/review/stopB2"
for model in mm8_m440 mm8_m440_club_astra; do
    python3 "$P/../claude_shared/reduction_uv_audit.py" "$P/export/$model.glb" "$P/ready/$model.glb" --self-test > "$O/uv_$model.txt"
done
