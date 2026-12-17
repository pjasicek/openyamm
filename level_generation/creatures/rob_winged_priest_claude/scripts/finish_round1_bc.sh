#!/bin/bash
# Winged priests B and C, review round 1 (2026-12-10). The coordinator's fit rule does not hold for these V tiers:
# the banners hang beside the body to the knees, so a fit window from 45 % of the base height lets them drive the
# fit (B 01 came out at scale 0.69: reverted, revert_bc_fit.sh), and a window below them (70 %) is under-determined
# (scales jump between views). So B and C are NOT resampled: the fit is measured only (window 0.70, record in
# outline_fit.json), RGB under alpha 0 zeroed, alpha holes, gate sheets with the measured fit row.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=$C/rob_winged_priest_claude/references_hd
S=$C/rise_of_baa/scripts
B=$C/mm6_cle_claude/references_hd
for t in b:xm1017:Harbinger c:xm1018:Ritualist; do
    tier=${t%%:*}; rest=${t#*:}; set=${rest%%:*}; name=${rest#*:}
    echo "== tier $tier"
    python3 $S/zero_clear_rgb.py $W/tier_$tier/0*.png | grep -c zeroed
    python3 $S/outline_fit.py --masters $W/tier_$tier --base $B --kind v --v-from 0.70 | grep -v "^    "
    python3 $S/alpha_holes.py $W/tier_$tier/0*.png | grep -v "^  "
    python3 $S/gate_sheet.py --masters $W/tier_$tier --native $C/rise_of_baa/native/$set/standing_views.png --base $B \
        --fit --title "tier ${tier^^} $name (round 1, not resampled)" | grep "png$"
    sha256sum $W/tier_$tier/0*.png
done
