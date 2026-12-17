#!/usr/bin/env bash
# T -> R phase, lane B1: set up the texpass toolkit in a family project (as l6_setup_texpass.sh for lane L6):
#  - copy the toolkit scripts from rob_prophet_claude/scripts (identical in every L6 project);
#  - stage work/before_texpass/<stem>.glb from work/source_<stem>.glb (t2r_carry_t.py: the base with the T export's
#    weights, rests and clips) when it exists, else from base/<stem>.glb;
#  - write texpass.json (the whole LOD0 body on one 2048 layout; head factor below) unless it exists;
#  - dump the layout mesh (work/lod0_before.npz).
# Head factor: 1.0 for the families with a 1K head set (the body paint's head texels are replaced by the head set, so a
# denser head would only waste body atlas), 1.5 otherwise (the L6 default).
# Usage: t2r_b1_texpass.sh <family> [...]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
src=$C/rob_prophet_claude/scripts
declare -A WORLD=([corrupted_angel]=mm7 [titan]=mm7 [monk]=mm6 [ghoul]=mm7 [harpy]=mm7 [djinn]=mm6 [storm_elemental]=mm6)
declare -A STEM=([corrupted_angel]=mm7_m150 [titan]=mm7_m414 [monk]=mm6_mnk1 [ghoul]=mm7_m470 [harpy]=mm7_m262
                 [djinn]=mm6_djn [storm_elemental]=mm6_djn)
declare -A MESH=([corrupted_angel]=M150 [titan]=Titan [monk]=Monk [ghoul]=Ghoul [harpy]=M262 [djinn]=Body.002
                 [storm_elemental]=Body.002)
declare -A HEADF=([corrupted_angel]=1.0 [titan]=1.0 [monk]=1.0 [ghoul]=1.0 [harpy]=1.0 [djinn]=1.0
                  [storm_elemental]=1.5)
for f in "$@"; do
  P=$C/rob_${f}_claude
  s=${STEM[$f]}
  mkdir -p "$P/scripts" "$P/work/before_texpass" "$P/texturing" "$P/textures" "$P/meshy" "$P/requests" "$P/export"
  for x in apply.py bake_ao.py dump.py glb.py glb_diff.py layout_check.py lod_check.py normal_carry.py resample.py \
           texlib.py tp.py uv.py; do
    cp -p "$src/$x" "$P/scripts/$x"
  done
  if [[ -f "$P/work/uv_rob1.npz" ]]; then
    echo "== $f: layout exists (locked); staging and dump skipped"
    continue
  fi
  if [[ -f "$P/work/source_$s.glb" ]]; then cp -p "$P/work/source_$s.glb" "$P/work/before_texpass/$s.glb"
  else cp -p "$P/base/$s.glb" "$P/work/before_texpass/$s.glb"; fi
  sha256sum "$P/work/before_texpass/$s.glb"
  if [[ ! -f "$P/texpass.json" ]]; then
    python3 "$C/rise_of_baa/scripts/t2r_texpass_json.py" "$P/texpass.json" "$f" "$s" "${WORLD[$f]}" "${MESH[$f]}" \
        "${HEADF[$f]}"
  fi
  echo "== $f: dump"
  python3 "$P/scripts/dump.py" | tail -2
done
