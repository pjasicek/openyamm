#!/usr/bin/env bash
# V-P batched route (MAP2_PLAN.md "Two slots per lane"): every Blender stage runs once over a list of props through
# scripts/vp_slot.sh (two V-P locks, then a hive slot).
#   scripts/batch_run.sh prep <prop>...    one Blender run of prep_uv over the props without an upload, then per prop
#                                          the layout gate and (passing) the 4K paint (Meshy, 10 credits, in parallel)
#   scripts/batch_run.sh finish <prop>...  bake (one run) -> maps -> export (one run) -> finalize, winding, measures
#                                          -> review strips (one run)
# Log: work/batch.log (BATCH lines).
set -uo pipefail
cd "$(dirname "$0")/.."
here=$(pwd); repo=$(cd ../../.. && pwd)
blender=(scripts/vp_slot.sh 16 /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/batch.py --)
log=work/batch.log
stage=$1; shift
if [[ $stage == prep ]]; then
  todo=(); for p in "$@"; do [[ -s meshy/$p/upload_v1.glb ]] || todo+=("$p"); done
  if (( ${#todo[@]} )); then
    args=(); for p in "${todo[@]}"; do [[ ${#args[@]} == 0 ]] || args+=(::); args+=("$p" v1); done
    "${blender[@]}" scripts/prep_uv.py "${args[@]}" > work/batch_prep_$$.log 2>&1
    grep -E "BATCH_|PREP_DONE|Traceback" work/batch_prep_$$.log >> $log
  fi
  for p in "$@"; do
    (
      [[ -s meshy/$p/upload_v1.glb ]] || { echo "BATCH prep $p NO_UPLOAD" >> $log; exit 1; }
      python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" work/$p/upload_mat.glb \
          --json work/$p/upload_quality.json --heatmap work/$p/upload_heat > work/$p/upload_quality.txt 2>&1
      python3 scripts/check_layout.py $p >> $log || { echo "BATCH prep $p GATE_FAIL" >> $log; exit 3; }
      if [[ ! -s meshy/meshy/${p}_retex_v1/texture_urls_0_base_color.png ]]; then
        python3 scripts/kit.py retex-request $p v1 > /dev/null
        scripts/meshy_job.sh ${p}_retex_v1 retexture 10 "retexture meshy-7 4K PBR on our UVs" > work/$p/retex.log 2>&1 \
            || { echo "BATCH prep $p RETEX_FAIL" >> $log; exit 4; }
      fi
      echo "BATCH prep $p PAINTED" >> $log
    ) &
  done
  wait
elif [[ $stage == finish ]]; then
  props=("$@")
  args=(); for p in "${props[@]}"; do [[ -s work/$p/ao.png ]] && continue; [[ ${#args[@]} == 0 ]] || args+=(::); args+=("$p" bake); done
  (( ${#args[@]} )) && "${blender[@]}" scripts/blend_stage.py "${args[@]}" > work/batch_bake_$$.log 2>&1
  grep -E "BATCH_|Traceback" work/batch_bake_$$.log >> $log 2>/dev/null
  for p in "${props[@]}"; do
    python3 scripts/maps.py $p > work/$p/maps.log 2>&1 || echo "BATCH maps $p FAILED" >> $log
    # Wave 2: emission by part (glow.json from the build, or props.json glow_boxes); a no-op without boxes.
    python3 scripts/glow_parts.py $p >> work/$p/maps.log 2>&1 || echo "BATCH glow_parts $p FAILED" >> $log
    # Meshy's red drift on chitin (map 1's lesson): props.json `chitin` regrades it to near-black purple, from the
    # fresh graded paint (kept as basecolor_paint.png).
    if python3 -c 'import json,sys; sys.exit(0 if json.load(open("props.json"))[sys.argv[1]].get("chitin") else 1)' $p; then
      cp work/$p/maps/basecolor.png work/$p/maps/basecolor_paint.png
      python3 scripts/chitin_grade.py $p >> work/$p/maps.log 2>&1 && grep CHITIN work/$p/maps.log | tail -1 >> $log
    fi
  done
  args=(); for p in "${props[@]}"; do [[ ${#args[@]} == 0 ]] || args+=(::); args+=("$p" export); done
  "${blender[@]}" scripts/blend_stage.py "${args[@]}" > work/batch_export_$$.log 2>&1
  grep -E "BATCH_|Traceback" work/batch_export_$$.log >> $log
  args=()
  for p in "${props[@]}"; do
    python3 scripts/finalize.py $p > work/$p/finalize.log 2>&1 || { echo "BATCH finalize $p FAILED" >> $log; continue; }
    w=$(python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/$p.glb | tail -1)
    python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" export/$p.glb --json work/$p/quality.json > work/$p/quality.txt 2>&1
    echo "BATCH finish $p winding: $w" >> $log
    [[ ${#args[@]} == 0 ]] || args+=(::); args+=("export/$p.glb" "review/${p}_tex.png" tex 420)
  done
  (( ${#args[@]} )) && "${blender[@]}" scripts/views.py "${args[@]}" > work/batch_views_$$.log 2>&1
  grep -E "BATCH_" work/batch_views_$$.log >> $log
fi
echo "BATCH_STAGE_DONE $stage $*" >> $log
