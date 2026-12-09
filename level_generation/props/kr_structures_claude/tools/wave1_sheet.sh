#!/bin/bash
# Wave 1's test-field sheet (PLAN.md rule 13): each finished piece's intended view or painting beside the test field's
# capture of it (testfield/tour.py wave1_* shots). Writes output/kore/review/P/wave1_testfield.jpg.
set -euo pipefail
K=/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore
C=/home/pjasicek/github/OpenYAMM/output/kore/P/testfield/captures
cd "$(dirname "$0")/.."
cap() { ls -t "$C"/*"$1".png 2>/dev/null | head -1; }
python3 tools/sheet.py wave1_testfield \
  "$K/views/raw/rind_v4_antenna_field.png" "$(cap wave1_dish)" \
  "$K/views/raw/rind_v4_antenna_field.png" "$(cap wave1_dish_tunnel)" \
  "$K/views/raw/rind_v6_rimeworks_foot.png" "$(cap wave1_fin_door)" \
  "$K/art/raw/r01_dock.png" "$(cap wave1_gate_spill)" \
  "$K/views/raw/d02_v2_tube_gallery.png" "$(cap wave1_row_b)" \
  "$K/views/raw/d01_v2_pressure_hall.png" "$(cap wave1_row_a)" \
  "$K/views/raw/first_v6_tree_halt.png" "$(cap wave1_structures)" \
  "$K/views/raw/first_v3_glasshouse.png" "$(cap wave1_glasshouse_l)" \
  --caption "kr_antenna_dish (rind_v4)" "kr_antenna_dish: the tunnel to the hatch" \
            "kr_radiator_fin_door (rind_v6)" "kr_gate_ring and kr_spill_arch (r01)" \
            "kr_specimen_tube, _broken, index lamp, console (d02_v2)" "canisters, kr_scan_emitter (d01_v2)" \
            "kr_halt, kr_ice_block, kr_lift_door_frame, kr_glasshouse_s (first_v6)" "kr_glasshouse_l (first_v3)"
