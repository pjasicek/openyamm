#!/usr/bin/env bash
# Lane B2 (T->R): per family, back up the installed T (engine source, checked = export) to work/before_t2r/,
# copy the installed base from assets_source into base/ (read only there), record sha256 and measure the base UVs.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
declare -A BASE=([rat]=mm6/models/mm6_rat [bat]=mm6/models/mm6_bat [serpentfly]=mm9/models/mm9_dfly
                 [griffin]=mm7/models/mm7_m258 [roc]=mm7/models/mm7_m390 [hydra]=mm7/models/mm7_m266)
for f in "$@"; do
  p=$c/rob_${f}_claude
  b=${BASE[$f]}
  s=$(basename "$b")
  mkdir -p "$p/work/before_t2r" "$p/base" "$p/review/uv_base"
  inst=$repo/assets_source/engine/models/rob_$f.glb
  echo "== $f"
  sha256sum "$inst" "$p/export/rob_$f.glb"
  cp -p "$inst" "$p/work/before_t2r/rob_${f}_t.glb"
  if [[ -f "$repo/assets_source/engine/models/rob_$f.cook.yml" ]]; then
    cp -p "$repo/assets_source/engine/models/rob_$f.cook.yml" "$p/work/before_t2r/rob_${f}_t.cook.yml"
  fi
  for g in "$repo/assets_source/worlds/$b".glb "$repo/assets_source/worlds/$b".cook.yml; do
    [[ -f "$g" ]] && cp -p "$g" "$p/base/"
  done
  sha256sum "$p/base/"* > "$p/base/SHA256SUMS"
  sha256sum "$p/work/before_t2r/"* > "$p/work/before_t2r/SHA256SUMS"
  cat "$p/base/SHA256SUMS"
  python3 "$c/claude_shared/texture_quality.py" "$p/base/$s.glb" --json "$p/review/uv_base/texq_base.json" \
      --heatmap "$p/review/uv_base/base" > "$p/review/uv_base/texq_base.log" 2>&1
  echo "texq exit $?"
  tail -20 "$p/review/uv_base/texq_base.log"
done
