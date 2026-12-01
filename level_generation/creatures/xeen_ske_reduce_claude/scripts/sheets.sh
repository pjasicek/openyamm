#!/usr/bin/env bash
# Review sheets: installed (work/before) left, candidate (export) right, same camera, textured (pair_sheet.py).
set -euo pipefail
cd "$(dirname "$0")/.."
B=work/before; E=export
SW=../../../assets_source/worlds/mm6/models/mm6_ske_sword.glb@Sword
AB="--attach $B/xeen_ske_helm.glb@mixamorig:Head --attach $B/xeen_ske_shield.glb@mixamorig:LeftForeArm --attach $SW"
AE="--attach-after $E/xeen_ske_helm.glb@mixamorig:Head --attach-after $E/xeen_ske_shield.glb@mixamorig:LeftForeArm --attach-after $SW"
PS="python3 scripts/pair_sheet.py $B/xeen_ske_a.glb $E/xeen_ske_a.glb"
$PS review/sheet_body_xske_a.png --skin xske_a $AB $AE --poses Standing:0,Walk2:%50,Jog:%50 --views front,three,back --size 300 &
$PS review/sheet_death_xske_a.png --skin xske_a $AB $AE --poses Death:%50,Death:%85,Dead:0.9 --views front,three,back,top --size 300 &
$PS review/sheet_cape_close_xske_a.png --skin xske_a $AB $AE --crop mixamorig:Spine1:0.5 --poses Standing:0,Attack:%30,Hit:%20,Sprint:%50 --views back,left,three --size 420 &
$PS review/sheet_helm_close_xske_a.png --skin xske_a $AB $AE --crop mixamorig:Head:0.25 --poses Standing:0,Dead:0.9 --views front,three,left,back --size 380 &
wait
$PS review/sheet_shield_close_xske_a.png --skin xske_a $AB $AE --crop mixamorig:LeftForeArm:0.35 --poses Standing:0,Attack:%40 --views left,front,three,back --size 380 &
for l in 1 2 3; do
  $PS review/sheet_helm_shield_lod${l}.png --skin xske_a $AB $AE --no-body --att-lod $l --poses Standing:0 --views front,three,left,back --size 300 &
done
$PS review/sheet_lod1_xske_a.png --skin xske_a $AB $AE --lod 1 --att-lod 1 --poses Standing:0,Jog:%50 --views front,three,back --size 300 &
wait
