#!/usr/bin/env bash
# T2R goatee split (lane B1, 2026-12-12): build work/source_mm6_djn.glb from the base, stage it and dump it
# (rise_of_baa/scripts/t2r_b1_texpass.sh djinn), then run the geometry gates into review/chin_t2r/.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_djinn_claude
O=$P/review/chin_t2r
mkdir -p "$O"
python3 "$P/scripts/t2r_goatee_split.py" "$P/base/mm6_djn.glb" "$P/work/source_mm6_djn.glb" \
    --report "$O/split_report.json" > "$O/split_report.log"
tail -1 "$O/split_report.log"
bash "$C/rise_of_baa/scripts/t2r_b1_texpass.sh" djinn | tee "$O/texpass_stage.log"
cmp "$P/work/source_mm6_djn.glb" "$P/work/before_texpass/mm6_djn.glb" && echo "staged copy identical to the source"
G=$O/gates.txt
{
  echo "== clips_unchanged.py base vs source"
  python3 "$C/rise_of_baa/scripts/clips_unchanged.py" "$P/base/mm6_djn.glb" "$P/work/source_mm6_djn.glb" || true
  echo "== clips and skin only (t2r_clips_only.py)"
  python3 "$P/scripts/t2r_clips_only.py" "$P/base/mm6_djn.glb" "$P/work/source_mm6_djn.glb" || true
  echo "== check_winding.py source"
  python3 "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$P/work/source_mm6_djn.glb" || true
  echo "== triangle counts per mesh: base"
  python3 "$P/scripts/t2r_chin_inspect.py" "$P/base/mm6_djn.glb" | grep -E '^[0-9]+ '
  echo "== triangle counts per mesh: source"
  python3 "$P/scripts/t2r_chin_inspect.py" "$P/work/source_mm6_djn.glb" | grep -E '^[0-9]+ '
  echo "== piece numbering base -> source (t2r_piece_map.py)"
  python3 "$P/scripts/t2r_piece_map.py" "$P/base/mm6_djn.glb" "$P/work/source_mm6_djn.glb"
  echo "== topology (goatee and cap shells)"
  python3 "$P/scripts/t2r_goatee_topo.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz"
  echo "== cap inside goatee (bind pose, face samples)"
  python3 "$P/scripts/t2r_cap_inside.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" --json "$O/cap_inside.json"
  echo "== cap folds (face normal dot with each edge neighbour, min 0.3)"
  python3 "$P/scripts/t2r_cap_folds.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" --json "$O/cap_folds.json"
  echo "== shading normals around the cap (corner normal vs face normal, min 0.5)"
  python3 "$P/scripts/t2r_corner_normals.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" --json "$O/corner_normals.json"
  python3 "$P/scripts/t2r_normal_diff.py" "$P/base/mm6_djn.glb" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz"
  echo "== cap showing with the goatee on (z-buffer, 8 views), LOD0 then LOD1"
  python3 "$P/scripts/t2r_chin_zbuf.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" 0 "$O/zbuf_lod0.png"
  python3 "$P/scripts/t2r_chin_zbuf.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" 1 "$O/zbuf_lod1.png"
  echo "== deformation over every clip"
  python3 "$P/scripts/t2r_chin_deform.py" "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" --frames 40 \
      --json "$O/deform.json"
  echo "== head islands (t2r_head_islands.py djinn)"
  python3 "$C/rise_of_baa/scripts/t2r_head_islands.py" djinn
} > "$G" 2>&1
echo "gates: $G"
