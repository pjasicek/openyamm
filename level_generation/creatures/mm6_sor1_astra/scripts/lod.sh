#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
w="$p/work"
root="$(realpath "$p/../../..")"
far="$p/../lod_repair_claude"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$w"
lod() { "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"; }
for step in "$@"; do
    case "$step" in
      levels) lod "$s/levels.py" ;;
      bake)
        lod "$far/scripts/unwrap_lods.py" "$w/reduced.glb" Sorcerer "$w/bake" 1:1024,2:512,3:256
        lod "$far/scripts/transfer_textures.py" "$w/reduced.glb" Sorcerer "$w/bake" 2,3 ;&
      near)
        lod "$s/near.py" "$w/reduced.glb" Sorcerer "$w/bake" 1 ;;
      finish)
        lod "$s/far_maps.py" ;&
      apply)
        lod "$far/scripts/apply_bake.py" "$w/reduced.glb" Sorcerer "$w/balanced" "$p/export/mm6_sor1_astra.glb" 1,2,3 ;;
      audit)
        LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 bash "$far/scripts/audit.sh" "$w/audit" "$p/export/mm6_sor1_astra.glb"
        cp "$w/audit/scores.tsv" "$p/review/s4/" ;;
      *) exit 1 ;;
    esac
done
