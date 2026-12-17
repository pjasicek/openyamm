#!/bin/bash
# Lane L1, 2026-12-10: the Soldier tiers B/C glaive prop masters (brief by L6: rob_soldier_claude/references_hd/
# prop_glaive/BRIEF.md). RUN 1 = 00 only from Maestro's frames; RUN 2 = 01-04 with the selected 00 as input 1.
#     l1_glaive_run.sh run1 | run2
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
P=$C/rob_soldier_claude/references_hd/prop_glaive
N=$C/rise_of_baa/native
NOTE="The native frames are small transparent PNGs (palette index 0 is background) of Maestro's soldier holding the glaive; views 0 front .. 4 back."
KEEP="Write the selected results into $P exactly under the file names of the brief, raw returns in $P/raw/ named <run>_*, a record in $P/generation_runs.json, and stop."
if [ "$1" = "run1" ]; then
    exec bash $S/l1_codex.sh rob_soldier_claude prop_glaive run1 "Follow the brief in $P/BRIEF.md exactly. This is RUN 1: generate ONLY $P/00_three_quarter.png (2048x2048, the whole glaive at a three-quarter angle, head up-right, butt down-left, diagonal, plain flat #808080 background, no shadow). Input 1 is the enlarged sheet of four native frames (the best look at the weapon), inputs 2-3 the side attack frames with the head in near profile, inputs 4-5 the front attack frames, input 6 the Lieutenant's standing sheet. $NOTE Read the head's shape off the frames carefully: one flat plane, a long straight top spike, a broad crescent blade on ONE side only with a longer upper horn and a shorter lower horn, a yellow-green collar ring, a pale grey-white round shaft, a dark iron butt cap. Use your built-in image generation; at most one corrective draft; pick the draft truest to the frames. $KEEP" \
        "$C/rob_soldier_claude/review/props/glaive_native_frames.png" "$N/xm1207/attack/xm1207ac2.png" "$N/xm1207/attack/xm1207ad2.png" \
        "$N/xm1207/attack/xm1207ac0.png" "$N/xm1207/attack/xm1207ad0.png" "$N/xm1207/standing_views.png"
else
    exec bash $S/l1_codex.sh rob_soldier_claude prop_glaive run2 "Follow the brief in $P/BRIEF.md exactly. This is RUN 2: the selected $P/00_three_quarter.png (input 1) passed Claude's gate and is frozen: it is the shape and paint authority. Generate $P/01_profile_full.png (4096x1024), 02_head_profile.png (2048x1024), 03_head_edge.png (2048x1024) and 04_head_back.png (2048x1024) as the brief's table says: flat orthographic look, plain flat #808080 background, no shadow; 01, 02 and 04 agree on the outline (02 is 01's head enlarged, 04 is 02 mirrored); the cutting edge UP, the head to the RIGHT in 01/02/03 and 04 mirrored as the brief says. Input 2 is the enlarged native frames sheet and input 3 an enlarged crop of the two side frames' heads, for checking the head's outline. CORRECTION TO THE BRIEF (Claude's gate, from the frames): the head is NOT bladed on one side only. As input 1 and the frames show, one side carries the broad axe blade with a CONVEX honed cutting edge between an upper and a lower horn, and the OTHER side carries a back fluke about half the blade's size, with a concave edge and one horn swept up and outward toward the spike; the spike has a small leaf-shaped swelling near its base. Keep exactly the outline of input 1: blade, fluke, swelling, socket, collar. In 01/02 put the blade's cutting edge UP (the fluke then points down). $NOTE Use your built-in image generation; at most one corrective regeneration per view; before selecting, compare 02 with 01's head and 04 with 02 mirrored, and pick the drafts that agree. $KEEP" \
        "$P/00_three_quarter.png" "$C/rob_soldier_claude/review/props/glaive_native_frames.png" "$P/raw/native_head_crops.png"
fi
