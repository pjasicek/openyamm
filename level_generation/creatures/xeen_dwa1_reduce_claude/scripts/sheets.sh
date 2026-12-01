#!/usr/bin/env bash
# Review sheets: installed (work/before) left, candidate (export) right, same camera, textured (pair_sheet.py).
set -euo pipefail
cd "$(dirname "$0")/.."
B=work/before/xeen_dwa1_cloaked.glb; E=export/xeen_dwa1_cloaked.glb
AX=../../../assets_source/worlds/mm6/models/mm6_dwa1_axe.glb@Axe
PS="python3 scripts/pair_sheet.py"
for s in a b c d; do
  $PS $B $E review/sheet_body_xdwa_$s.png --skin xdwa_$s --attach $AX --poses Standing:0,Walk2:%50,Sprint:%50 --views front,three,back --size 300 &
done
wait
$PS $B $E review/sheet_death_xdwa_a.png --skin xdwa_a --attach $AX --poses Death:%45,Death:%80,Dead:0.9 --views front,three,back,top --size 300 &
$PS $B $E review/sheet_cape_close_xdwa_c.png --skin xdwa_c --crop B_Spine1:0.55 --poses Standing:0,Attack:%30,Fidget:%50,Run2:%50 --views back,left,three --size 420 &
$PS $B $E review/sheet_face_xdwa_a.png --skin xdwa_a --crop B_Head:0.2 --poses Standing:0 --views front,three,left --size 360 &
$PS $B $E review/sheet_lod1_xdwa_a.png --skin xdwa_a --lod 1 --poses Standing:0,Sprint:%50 --views front,three,back --size 300 &
wait
