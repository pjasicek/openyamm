#!/bin/bash
# Lane L1, 2026-12-10: Codex region repaint of the Plague Zombie body views after the part-shaped conform
# (l1_conform_zombie.sh): the body under the helmet and the boot (separate models) and the outline strips.
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
HEAD="on the head: the bare top of the zombie's skull, lavender-grey dead skin with very short dark stubble and blotches, as the skin of the face and neck (NO helmet, NO goggles, NO headband: the helmet is a separate model)"
LEG="on the LEFT lower leg: the olive-brown baggy trouser leg with dark stains continuing down to its frayed, flared hem, then the bare lavender-grey zombie foot with toes (NO boot: the boot is a separate model)"
EDGE="thin strips along the outline: continue the arm skin, the shirt, the trousers and the feet next to them"
bash $S/l1_region_edit.sh rob_zombie_claude . region_z $C/rob_zombie_claude/references_hd/raw/preconform/00_three_quarter.png \
    "00_three_quarter.png|$HEAD; $LEG; $EDGE" \
    "01_front.png|$HEAD; $LEG; $EDGE" \
    "02_back.png|$HEAD (seen from the back: the back of the skull above the ears); $LEG (seen from the back: the heel); on the shirt's right flank: the same mottled, stained brown shirt cloth as around it, no wound; $EDGE" \
    "03_left.png|$HEAD (seen from the side, above the brow and the ear); $LEG (the NEAR leg, seen from the side, toes pointing IMAGE LEFT); $EDGE" \
    "04_right.png|$HEAD (seen from the side, above the brow and the ear); $LEG (the FAR leg, seen from the side behind the near bare gory leg, toes pointing IMAGE RIGHT); $EDGE"
