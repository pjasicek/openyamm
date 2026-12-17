#!/usr/bin/env bash
# rob_zombie T2R (lane B3): tiers A and B composed from their Meshy retextures: body 2K (l6_compose.py on uv_rob1) and
# head 1K (l6_compose_head.py on uv_head1 = uv_head3, neck seam matched to the same tier's body paint).
set -euo pipefail
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for t in a b; do
    python3 "$S/l6_compose.py" zombie "$t" "meshy/retexture_body_${t}_v1" | tail -1 | cut -c1-400
    python3 "$S/l6_compose_head.py" zombie "$t" "meshy/retexture_head_${t}_v1" --body "$t" | tail -1 | cut -c1-600
done
python3 "$(dirname "$0")/b3_neck_and_ribs.py"
