#!/bin/bash
# Lane M2, 2026-12-12: griffin tier C review round 2 (identity): Maestro's steel helm with gold-tipped ear guards and
# the silver neck guard over a white bib, painted onto the existing tier C masters by a Codex edit per view
# (l1_fix_edit.sh). Claude composites the head and neck back inside a polygon, alpha untouched (m2_griffc_r2.py).
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
N=level_generation/creatures/rise_of_baa/native/xm1084/standing_views.png
ARM="Paint ARMOUR onto the griffin's head and neck, on the shapes already there (do not change the outline): (1) a STEEL-GREY metal HELM over the crown, the brow and the upper root of the beak: a smooth polished cap with a raised rim just above the eyes and a narrow nose strip running down onto the root of the beak; the eyes and most of the beak stay visible and yellow; (2) the two pointed ear tufts on top of the head become the helm's EAR GUARDS: steel plates with bright GOLD tips; (3) a SILVER NECK GUARD: a curved, rimmed metal plate over the front of the neck and the upper chest, with WHITE feathers (a white bib) showing around and below it. Look at Maestro's reference (the last input) for the look: a grey steel helm, gold ear tips, a silver plate on the white neck. Keep the white feathers of the neck where the armour does not cover them, and keep the black chest, the wings, the lion body, the legs and everything else exactly as they are."
exec bash $S/l1_fix_edit.sh rob_griffin_claude tier_c r2 "$N" \
    "00_three_quarter.png|$ARM Do this view FIRST; the other four views must show the same helm, ear guards and neck guard, matching this one." \
    "01_front.png|$ARM Front view: the helm cap and nose strip are seen from the front, the neck guard is a wide plate across the front of the neck above the black chest. Match the edited 00_three_quarter." \
    "02_back.png|$ARM Back view: only the back of the helm cap and the two ear guards with gold tips show on the back of the head; the neck guard is hidden or shows only as its rim edges at the sides of the neck. Match the edited 00_three_quarter." \
    "03_left.png|$ARM Side view: the helm in profile (cap, brow rim, nose strip to the beak root), one or two ear guards with gold tips, the neck guard as a curved plate on the front of the neck. Match the edited 00_three_quarter." \
    "04_right.png|$ARM Side view: the helm in profile (cap, brow rim, nose strip to the beak root), one or two ear guards with gold tips, the neck guard as a curved plate on the front of the neck. Match the edited 00_three_quarter."
