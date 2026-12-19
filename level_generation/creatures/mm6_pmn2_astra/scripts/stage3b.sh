#!/usr/bin/env bash
# Local repaint from the two receipts, with the renewed 3a freeze already in place.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export ASTRA3A=1 TMPDIR="$p/work/s3a" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
local_pass() {
    "$root/tools/heavy.sh" 12 python3 -B "$s/$1.py" "${@:2}"
}
local_pass check3a
local_pass returns
local_pass paint
local_pass colour_gate cloth
local_pass dye
local_pass colour_gate
local_pass company
bash "$s/rebuild.sh" pack
bash "$s/rebuild.sh" audit_scene
local_pass check3b
bash "$s/rebuild.sh" lit \
    {a,b,c,d}_{front,turn,side,back} head_{06,07,08,09,10} eye_{2,4}_{0,35,90,135,180,225} \
    belt hand_R hand_L elbow boots lining hem neck staff club Attack Dead pfem gua pman mip_{4,6,8}_{0,1} inside
local_pass sheets
