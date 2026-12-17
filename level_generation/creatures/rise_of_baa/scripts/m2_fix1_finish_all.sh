#!/bin/bash
# Lane M2, 2026-12-12: finish and record the round-1 touch-ups of rat C, bat A, bat C, serpentfly A and C, then write
# the new hashes into creature_3d_progress.json.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
F=$S/m2_fix1_finish.sh
bash $F rat tier_c xm1189 "rob_rat tier C Plague Rat (xm1189), T2R fix 1" \
    "tail-root band: an even blue ring in every view (00/03/04: Codex's plain ring replaces the glow flare, starburst and fur glow; all five: one shared ring blue); white head spikes: one row on the head midline and nape (01, 02 from Codex's fix edit, old arc and neck-edge spikes covered)" \
    "m2_fix1_codex.sh rat_c; m2_fix1_ratc.py" raw/fix_edit || exit 1
bash $F bat . xm1007 "rob_bat tier A Night Bat (xm1007), T2R fix 1" \
    "membranes graded to a mid ash grey with a slight mauve tint, darker on the underside (01 darkest, 02 lightest); body fur darker towards brown-black" \
    "m2_fix1_grade.py bat_a" || exit 1
bash $F bat tier_c xm1009 "rob_bat tier C Plague Bat (xm1009), T2R fix 1" \
    "03/04: red halo on the cheek fur around the eyes taken back to the fur colour, side-view fur lifted to the front view's brightness; 02: red belly tint taken off the rump" \
    "m2_fix1_grade.py bat_c" || exit 1
bash $F serpentfly . xm1028 "rob_serpentfly tier A Serpentfly (xm1028), T2R fix 1" \
    "eyes repainted bright emerald green in all views (highlight kept)" "m2_fix1_serp_eyes.py" || exit 1
bash $F serpentfly tier_c xm1030 "rob_serpentfly tier C Plague Serpentfly (xm1030), T2R fix 1" \
    "body from Codex's fix edit (one row of orange-red dorsal points along the spine, speckles gone), remaining orange flecks taken to the local scale colour, hard belly highlights compressed; head and wings unchanged" \
    "m2_fix1_codex.sh serp_c; m2_fix1_serpc.py" raw/fix_edit || exit 1
for f in rat bat serpentfly; do
    python3 $S/m2_record.py $C/rob_${f}_claude t2r_tier_a=. t2r_tier_c=tier_c --note gate=conformed_iou_1.000 \
        --note fix1=orchestrator_touchups_after_review_round_1 | grep -c "references_hd"
done
