#!/bin/bash
# Lane M1 (T2R, 2026-12-12): finish the skeleton tiers, then re-conform tier A's 02_back with its toes painted out
# (Codex drew bone toes at the heels of the rag-wrapped boots in the back view).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
bash $S/m1_finish.sh skeleton rob_skeleton_claude mm7_m398_claude/references_hd \
    ".:xm1199:Blight Skeleton (799), tier A" "tier_b:xm1200:Bone Knight (800), tier B" \
    "tier_c:xm1201:Grave Knight (801), tier C"
echo "=== tier A 02_back paint-out"
python3 $S/conform_to_base.py --masters $C/rob_skeleton_claude/references_hd --base $C/mm7_m398_claude/references_hd \
    --views 02_back.png --paint-out "298,1402;378,1402;378,1448;298,1448" \
    --paint-out "646,1402;727,1402;727,1448;646,1448" 2>&1 | tail -3
python3 $S/gate_sheet.py --masters $C/rob_skeleton_claude/references_hd \
    --native $C/rise_of_baa/native/xm1199/standing_views.png --base $C/mm7_m398_claude/references_hd --fit \
    --title "Blight Skeleton (799), tier A (conformed)" 2>&1 | tail -1
