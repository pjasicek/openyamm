#!/usr/bin/env bash
# T -> R phase, lane B1 (rise_of_baa/lanes/T2R_PLAN_20261212.md, build step 1 and the backup): for each family
#  - copy the installed T export (assets_source/engine/models/rob_<family>*.glb) to work/before_t2r/ as
#    rob_<family>*_t.glb (comparison and rollback), with sha256;
#  - copy the base's installed source GLB and its props from assets_source/worlds/<world>/models/ into base/ (never
#    from assets_dev), with base/SHA256SUMS;
#  - clips_unchanged.py base vs T (what the T version changed: grip fixes, added clips);
#  - texture_quality.py on the base's own UVs (review/uv_base/).
# Read only on assets_source. Usage: t2r_b1_copy.sh <family> [...]
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
declare -A WORLD=([corrupted_angel]=mm7 [titan]=mm7 [monk]=mm6 [ghoul]=mm7 [harpy]=mm7 [djinn]=mm6 [storm_elemental]=mm6)
declare -A STEM=([corrupted_angel]=mm7_m150 [titan]=mm7_m414 [monk]=mm6_mnk1 [ghoul]=mm7_m470 [harpy]=mm7_m262
                 [djinn]=mm6_djn [storm_elemental]=mm6_djn)
for f in "$@"; do
  P=$C/rob_${f}_claude
  w=${WORLD[$f]}; s=${STEM[$f]}
  mkdir -p "$P/work/before_t2r" "$P/base" "$P/review/uv_base"
  echo "== $f ($w/$s)"
  for g in "$R/assets_source/engine/models/rob_${f}"*.glb; do
    b=$(basename "$g" .glb)
    [[ -f "$P/work/before_t2r/${b}_t.glb" ]] || cp -p "$g" "$P/work/before_t2r/${b}_t.glb"
  done
  (cd "$P/work/before_t2r" && sha256sum ./*_t.glb > SHA256SUMS_T)
  cat "$P/work/before_t2r/SHA256SUMS_T"
  for g in "$R/assets_source/worlds/$w/models/$s.glb" "$R/assets_source/worlds/$w/models/${s}_"*.glb; do
    [[ -f $g ]] || continue
    cp -p "$g" "$P/base/"
  done
  (cd "$P/base" && sha256sum ./*.glb > SHA256SUMS)
  cat "$P/base/SHA256SUMS"
  python3 "$S/clips_unchanged.py" "$P/base/$s.glb" "$P/work/before_t2r/rob_${f}_t.glb" > "$P/work/before_t2r/clips_base_vs_t.txt" 2>&1
  tail -12 "$P/work/before_t2r/clips_base_vs_t.txt"
  python3 "$C/claude_shared/texture_quality.py" "$P/base/$s.glb" --json "$P/review/uv_base/texq_base.json" \
      --heatmap "$P/review/uv_base/base" > "$P/review/uv_base/texq_base.log" 2>&1
  tail -6 "$P/review/uv_base/texq_base.log"
  python3 "$S/l1_glb_info.py" "$P/base/$s.glb"
done
