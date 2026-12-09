#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m246_rework_codex
lod=level_generation/creatures/lod_repair_claude/scripts
audit=level_generation/creatures/audit_mm678_20261111/lod_audit
guard=output/xeen_model_remake/heavyslot.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 LOD_RENDER_CULL=1
for side in before after; do
  dir=$p/review/$side/lod
  root=$p/export
  if [[ $side = before ]]; then root=$p/work/before_rework; fi
  mkdir -p "$dir"
  "$guard" 4 python3 "$audit/lod_static.py" "$root/mm7_m246.glb" > "$dir/static.json"
  "$guard" 4 python3 "$audit/shadow_check.py" 110 "$root/mm7_m246.glb" > "$dir/shadow.json"
  "$guard" 4 python3 "$lod/lod_split.py" "$dir" "$root/mm7_m246.glb" "$root/mm7_m246_sword.glb" > "$dir/splits.tsv"
  "$guard" 16 tools/run_creature_blender.sh "$p/scripts/lod_render.py" "$dir" mm7_m246,mm7_m246_sword > "$dir/render.log"
  python3 "$lod/lod_score.py" "$dir" > "$dir/scores.tsv"
  [[ $(wc -l < "$dir/scores.tsv") = 7 ]]
  for stem in mm7_m246 mm7_m246_sword; do for i in 0 1 2 3; do rm "$dir/$stem/lod$i.glb"; done; done
done
