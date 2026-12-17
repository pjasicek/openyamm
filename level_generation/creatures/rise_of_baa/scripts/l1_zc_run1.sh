#!/bin/bash
# Lane L1, 2026-12-10: claim rob_cerberus, then RUN 1 of the Plague Zombie (V) and the Cerberus (R) in parallel.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
mkdir -p $C/rob_cerberus_claude/references_hd/work
out=$(python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py claim --project $C/rob_cerberus_claude \
    --identity engine:rob_cerberus --owner rob_L1 2>&1)
token=$(echo "$out" | grep -o '"token": "[^"]*"' | cut -d'"' -f4)
if [ -z "$token" ]; then
    echo "cerberus claim FAILED: $out"
    exit 1
fi
echo "$token" > $C/rob_cerberus_claude/references_hd/work/l1_lease_token.txt
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
Z=level_generation/creatures/rob_zombie_claude/references_hd
H=level_generation/creatures/rob_cerberus_claude/references_hd
bash $S/l1_codex.sh rob_zombie_claude . run1 "Follow the brief in $Z/CODEX_BRIEF.md exactly. This is RUN 1: generate ONLY $Z/00_three_quarter.png as an EDIT of input 1 (the base zombie 00_three_quarter.png): keep the body, pose and every body outline pixel, same canvas, scale and position; ADD Maestro's torn tan-brown short-sleeved shirt, the steel miner's cap with goggles and ONE tall brown boot on his LEFT leg; repaint the skin pale bluish grey-lavender and the trousers dark brown mottled. Input 2 is Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back; in view 0 his right hand is on the IMAGE LEFT). No pickaxe. Use your built-in image generation; at most one corrective draft. $KEEP Raw returns in raw/ named run1_*. Write generation_runs.json and stop." \
    level_generation/creatures/mm7_m438_claude/references_hd/00_three_quarter.png \
    level_generation/creatures/rise_of_baa/native/xm1231/standing_views.png &
sleep 2
bash $S/l1_codex.sh rob_cerberus_claude . run1 "Follow the brief in $H/CODEX_BRIEF.md exactly. This is RUN 1: generate ONLY $H/00_three_quarter.png (1536 x 1024 landscape) as an EDIT of input 1 (the base hound 00_three_quarter.png): keep every outline pixel (body, legs, head, the three horns, jaws, spines, tail), same canvas, scale and position; repaint only: shaggy near-black fur painted on, dark horns, small red eyes, Maestro's dark red mouth with no orange glow. Input 2 is Maestro's sheet (transparent PNG, palette index 0 is background): colours only, not shape. Keep ONE head (the extra heads share this head's paint). Use your built-in image generation; at most one corrective draft; before selecting compare the draft's alpha with input 1 (alpha IoU) and pick the closer draft that has the paint. $KEEP Raw returns in raw/ named run1_*. Write generation_runs.json and stop." \
    level_generation/creatures/hh_hound_claude/references_hd/00_three_quarter.png \
    level_generation/creatures/rise_of_baa/native/xm1078/standing_views.png &
wait
