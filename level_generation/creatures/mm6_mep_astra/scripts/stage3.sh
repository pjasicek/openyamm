#!/usr/bin/env bash
# Offline only. Start from the approved rig, frozen UVs, local returns and their receipts.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
py() { bash "$s/rebuild.sh" py "$@"; }
blender() { worker="$1" bash "$s/rebuild.sh" blender "${@:2}"; }
py returns
py company
py tier_ramps
py paint
py maps_check
blender static paint
py uv_check after
blender materials
blender lit raw a_face_0 a_face_-36 a_game_0 a_tiny_0 a_front a_trim a_feet a_palm a_grip a_neck a_far
blender lit {a,b,c}_{far,game_0,game_-36,game_36,tiny_0,tiny_-36,tiny_36,face_0,face_-36,front,armed,back,side,angle,trim,edge,button,cuff,elbow} \
    a_neck b_nape c_neck a_face_68 c_face_-75 a_grip b_fist c_hand a_palm a_feet c_heel b_hem \
    pman pmn2 a_look_-40_16 c_look_40_-16
py sheets
