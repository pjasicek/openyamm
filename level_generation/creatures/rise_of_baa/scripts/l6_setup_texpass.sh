#!/usr/bin/env bash
# Lane L6, wave-1 R families: copy the texpass toolkit (rob_soldier_claude/scripts: texpass-2 with TEXPASS/BEFORE)
# into the family project, stage the base for it (work/before_texpass/<stem>.glb), write texpass.json (the whole LOD0
# body on one 2K layout, head 1.5x denser: these bases carry no separate head material), then dump the layout mesh.
# Usage: l6_setup_texpass.sh <family> [...]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
src=$c/rob_soldier_claude/scripts
declare -A WORLD=([servant]=mm7 [devotee]=mm6 [prophet]=mm7 [recruit]=mm7 [crossbowman]=mm7)
declare -A STEM=([servant]=mm7_m274 [devotee]=mm6_sor1 [prophet]=mm7_m174 [recruit]=mm7_m226 [crossbowman]=mm7_m154)
declare -A MESH=([servant]=M274 [devotee]=Sorcerer [prophet]=M174 [recruit]=M226 [crossbowman]=M154)
for f in "$@"; do
  p=$c/rob_${f}_claude
  s=${STEM[$f]}
  mkdir -p "$p/scripts" "$p/work/before_texpass" "$p/texturing" "$p/textures" "$p/meshy" "$p/requests" "$p/export"
  for x in apply.py bake_ao.py dump.py glb.py glb_diff.py layout_check.py lod_check.py normal_carry.py resample.py \
           texlib.py tp.py uv.py; do
    cp -p "$src/$x" "$p/scripts/$x"
  done
  # a family whose geometry changes before the layout (rob_prophet: crown cut) stages work/source_<stem>.glb
  if [[ -f "$p/work/source_$s.glb" ]]; then cp -p "$p/work/source_$s.glb" "$p/work/before_texpass/$s.glb"
  else cp -p "$p/base/$s.glb" "$p/work/before_texpass/$s.glb"; fi
  if [[ ! -f "$p/texpass.json" ]]; then
    cat > "$p/texpass.json" <<EOF
{
 "comment": "rob_${f} (R of ${s}, lane L6): texpass toolkit config. The whole LOD0 body (head included; the base has no separate head material) gets one new uv_atlas layout at 2048, the head 1.5x denser. targets names the base the copy started from; nothing is installed to ${WORLD[$f]}.",
 "targets": [["${WORLD[$f]}", "${s}"]],
 "layout_meshes": ["${MESH[$f]}"],
 "head_bones": ["B_Head"],
 "head_factor": 1.5,
 "group_factors": {},
 "head_upload": false,
 "no_ao_meshes": [],
 "ao_reach": 0.03,
 "layout": "work/uv_rob1.npz"
}
EOF
  fi
  echo "== $f: dump"
  (cd "$p/scripts" && python3 dump.py)
done
