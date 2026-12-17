#!/usr/bin/env bash
# Lane B2 (T->R): copy the texpass toolkit (rob_soldier_claude/scripts, the same files as rob_prophet's) into each
# family project, stage the starting geometry in work/before_texpass/<stem>.glb (rat: the base with MM6's collar
# studs removed, as the installed T has it) and dump the layout meshes (texpass.json written by hand beforehand).
# Usage: setup_texpass.sh <family> [...]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
src=$c/rob_soldier_claude/scripts
declare -A STEM=([rat]=mm6_rat [bat]=mm6_bat [serpentfly]=mm9_dfly [griffin]=mm7_m258 [roc]=mm7_m390 [hydra]=mm7_m266)
for f in "$@"; do
  p=$c/rob_${f}_claude
  s=${STEM[$f]}
  mkdir -p "$p/scripts" "$p/work/before_texpass" "$p/texturing" "$p/textures" "$p/meshy" "$p/requests" "$p/export"
  for x in apply.py bake_ao.py dump.py glb.py glb_diff.py layout_check.py lod_check.py normal_carry.py resample.py \
           texlib.py tp.py uv.py; do
    if [[ -e "$p/scripts/$x" ]] && ! cmp -s "$src/$x" "$p/scripts/$x"; then
      echo "$f: scripts/$x exists and differs; not overwritten" >&2; exit 1
    fi
    cp -p "$src/$x" "$p/scripts/$x"
  done
  if [[ $f == rat ]]; then
    python3 "$p/scripts/remove_collar.py" "$p/base/$s.glb" "$p/work/source_$s.glb"
    cp -p "$p/work/source_$s.glb" "$p/work/before_texpass/$s.glb"
  else
    cp -p "$p/base/$s.glb" "$p/work/before_texpass/$s.glb"
  fi
  sha256sum "$p/work/before_texpass/$s.glb"
  echo "== $f: dump"
  python3 "$p/scripts/dump.py"
  if [[ -f "$p/texpass_wing.json" ]]; then
    echo "== $f: dump (wings)"
    TEXPASS=texpass_wing.json python3 "$p/scripts/dump.py"
  fi
done
