#!/usr/bin/env bash
# Route BP for several props, batched (every Blender stage once over the list, one P-M heavy slot at a time):
#   scripts/bp_run.sh build <prop>...   scripts/build_<prop minus kr_>.py -> work/<prop>/geometry.glb, clay preview sheet
#   scripts/bp_run.sh prep <prop>...    prep_uv (one Blender run) -> layout gate -> clay renders of the locked uploads
#                                       (one run) -> Codex paint-overs (parallel) -> 4K paint (10 credits each, parallel)
#   scripts/bp_run.sh finish <prop>...  scripts/batch_run.sh finish (bake, maps, export, finalize, winding, measures)
# Log: work/bp.log. A prop whose gate fails stops there unpainted.
set -uo pipefail
cd "$(dirname "$0")/.."
here=$(pwd); repo=$(cd ../../.. && pwd)
log=work/bp.log
stage=$1; shift
blender=(scripts/vp_slot.sh 16 /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/batch.py --)
if [[ $stage == build ]]; then
  # Stint 3 ordering: the canister (lane D's chests) finishes first (work/kr_canister/FINISH_TRIED).
  until [[ -f work/kr_canister/FINISH_TRIED ]]; do sleep 10; done
  scripts/blend_many.sh $(for p in "$@"; do echo scripts/build_${p#kr_}.py; done) >> $log 2>&1
  args=(); for p in "$@"; do [[ ${#args[@]} == 0 ]] || args+=(::); args+=(work/$p/geometry.glb work/$p/preview 512); done
  "${blender[@]}" scripts/clay_views.py "${args[@]}" >> $log 2>&1
  for p in "$@"; do
    python3 - "$p" <<'PY'
import sys
from PIL import Image
p = sys.argv[1]
ims = [Image.open(f'work/{p}/preview/clay_{v}.png') for v in ('00_three_quarter', '01_front', '03_left', '02_back')]
c = Image.new('RGB', (1024, 1024), (60, 60, 64))
for i, im in enumerate(ims):
    c.paste(im, ((i % 2) * 512, (i // 2) * 512), im)
c.save(f'work/{p}/preview/sheet.png')
print('PREVIEW', p)
PY
  done
elif [[ $stage == prep ]]; then
  todo=(); for p in "$@"; do [[ -s meshy/$p/upload_v1.glb ]] || todo+=("$p"); done
  if (( ${#todo[@]} )); then
    args=(); for p in "${todo[@]}"; do mkdir -p work/$p meshy/$p; [[ ${#args[@]} == 0 ]] || args+=(::); args+=("$p" v1); done
    "${blender[@]}" scripts/prep_uv.py "${args[@]}" > work/bp_prep_$$.log 2>&1
    grep -E "BATCH_|PREP_DONE|Traceback" work/bp_prep_$$.log >> $log
  fi
  passed=()
  for p in "$@"; do
    python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" work/$p/upload_mat.glb \
        --json work/$p/upload_quality.json --heatmap work/$p/upload_heat > work/$p/upload_quality.txt 2>&1
    if python3 scripts/check_layout.py $p >> $log; then passed+=("$p"); else echo "BP prep $p GATE_FAIL" >> $log; fi
  done
  (( ${#passed[@]} )) || exit 3
  args=()
  for p in "${passed[@]}"; do
    [[ -s meshy/$p/references_hd/clay_04_right.png ]] && continue
    [[ ${#args[@]} == 0 ]] || args+=(::); args+=(meshy/$p/upload_v1.glb meshy/$p/references_hd 1024)
  done
  (( ${#args[@]} )) && "${blender[@]}" scripts/clay_views.py "${args[@]}" >> $log 2>&1
  for p in "${passed[@]}"; do
    (
      if [[ ! -s meshy/$p/references_hd/04_right.png ]]; then
        python3 scripts/kit.py clay-brief $p > /dev/null && python3 scripts/kit.py codex $p >> work/masters.log 2>&1
      fi
      [[ -s meshy/$p/references_hd/04_right.png ]] || { echo "BP prep $p NO_PAINTOVER" >> $log; exit 1; }
      # Wave 2: BP_STOP=paintover stops before the paid paint, so the paint-overs are checked first.
      [[ ${BP_STOP:-} == paintover ]] && { echo "BP prep $p PAINTOVER_READY" >> $log; exit 0; }
      if [[ ! -s meshy/meshy/${p}_retex_v1/texture_urls_0_base_color.png ]]; then
        python3 scripts/kit.py retex-request $p v1 > /dev/null
        scripts/meshy_job.sh ${p}_retex_v1 retexture 10 "$p: retexture meshy-7 4K PBR on our built mesh's UVs (Codex paint-overs)" \
            > work/$p/retex.log 2>&1 || { echo "BP prep $p RETEX_FAIL" >> $log; exit 4; }
      fi
      echo "BP prep $p PAINTED" >> $log
    ) &
  done
  wait
elif [[ $stage == finish ]]; then
  scripts/batch_run.sh finish "$@"
fi
echo "BP_STAGE_DONE $stage $*" >> $log
