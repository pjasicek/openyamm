#!/bin/bash
# Wave 2's test-field sheet (PLAN.md rule 13): each wave-2 structure's intended view beside the test field's capture
# of it (testfield/tour.py wave2_* shots). Writes output/kore/review/P/wave2_testfield.jpg.
set -euo pipefail
K=/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore
C=/home/pjasicek/github/OpenYAMM/output/kore/P/testfield/captures
cd "$(dirname "$0")/.."
cap() { ls -t "$C"/*"$1".png 2>/dev/null | head -1; }
python3 tools/sheet.py wave2_testfield \
  "$K/views/raw/first_v6_tree_halt.png" "$(cap wave2_tree_halt)" \
  "$K/views/raw/first_v7_heartwood_door.png" "$(cap wave2_heartwood_door)" \
  "$K/views/raw/first_v5_apiary.png" "$(cap wave2_spires)" \
  "$K/views/raw/first_v4_aqueduct.png" "$(cap wave2_aqueduct)" \
  "$K/views/raw/first_v10_season_lock.png" "$(cap wave2_lock_gate)" \
  "$K/views/raw/first_v9_lilymere.png" "$(cap wave2_aviary)" \
  "$K/views/raw/d06_v5_crown.png" "$(cap wave2_petals)" \
  "$K/views/raw/d05_v3_dance_floor.png" "$(cap wave2_row)" \
  --caption "kr_first_tree_trunk + crown (first_v6)" "Heartwood's door (first_v7)" \
            "kr_apiary_spire, _door, wax caps (first_v5)" "kr_aqueduct, pier, hull module (first_v4)" \
            "kr_lock_wall, kr_lock_gate (first_v10)" "kr_aviary_dome (first_v9)" \
            "kr_petal_storm (d06_v5)" "wave 2 row: taps, smoker, vat, coupling, anchor, fungus cap, impeller"
