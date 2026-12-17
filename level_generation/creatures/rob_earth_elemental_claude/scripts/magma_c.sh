#!/usr/bin/env bash
# rob_earth_elemental T2R (lane B3): the Magma tier's glow from C's own lava (scripts/magma_paint.py's mask, on the new
# layout): the mask gutter-filled, then claude_shared/emission.py on skin c's material (every LOD shares it until the
# far-LOD repair, which transfers the emissive map), colour and pulse as the T version (1.0, 0.2, 0.03; 0.2 / 3 s).
# Usage: magma_c.sh <in glb> <out glb>
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_earth_elemental_claude
cp "$P/textures/rob_c_lava_mask.png" "$P/textures/rob_c_final_emissive_mask.png"
python3 "$C/claude_shared/gutter_fill.py" "$P/work/uv_rob1.npz" "$P/textures/rob_c_final_emissive_mask.png" --in-place \
    | tail -1
python3 "$C/claude_shared/emission.py" "$1" "$2" --material EarthElemental_C \
    --mask "$P/textures/rob_c_final_emissive_mask.png" --color rob_earth_elemental_c=1.0,0.2,0.03 --pulse 0.2,3 | tail -2
