#!/usr/bin/env bash
# Lane L8 batch 3: worker W1's families (Corrupted Angel, Skeleton, Titan, Djinn) and the Titan's emissive sword,
# an attachment of its own (engine/models/rob_titan_sword.glb, bound on node Sword in place of mm7_m414_sword).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
s=$repo/level_generation/creatures/rise_of_baa/scripts
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" \
  "$repo/level_generation/creatures/rob_titan_claude/export/rob_titan_sword.glb" --engine
bash "$s/install_batch3.sh" corrupted_angel skeleton titan djinn
