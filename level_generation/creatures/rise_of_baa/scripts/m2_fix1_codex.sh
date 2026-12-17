#!/bin/bash
# Lane M2, 2026-12-12: the orchestrator's targeted touch-ups after review round 1 that need painted structure
# (rat C spikes and tail band, serpentfly C dorsal points and speckles). Codex edits through l1_fix_edit.sh; Claude
# composites them back inside a region mask with alpha untouched (m2_fix1_composite.py).
#     m2_fix1_codex.sh rat_c | serp_c
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
N=level_generation/creatures/rise_of_baa/native
case "$1" in
rat_c)
    BAND="The blue band around the root of the tail (where the furry rump meets the bare pink tail): make it an even, plain blue ring of the same width all the way round, painted like a dull blue skin band with soft shading; remove every glow flare, light bloom and white starburst on and around it, and remove any blue glow haze on the fur and tail next to it."
    SPIKES="The short white bony spikes on the head: they must form ONE single row running along the top midline of the head from between the ears back along the nape of the neck (a crest down the centre line, as in the side views), small, evenly spaced and the same size."
    exec bash $S/l1_fix_edit.sh rob_rat_claude tier_c fix1 "$N/xm1189/standing_views.png" \
        "00_three_quarter.png|$BAND Leave the head, the spikes and everything else as they are." \
        "03_left.png|$BAND Leave the head, the spikes and everything else as they are." \
        "04_right.png|$BAND Leave the head, the spikes and everything else as they are." \
        "01_front.png|$SPIKES In this front view the crest is seen end-on: replace the arc of spikes across the crown with a short single row on the centre line of the head top, between the ears, running back over the head. Change nothing else." \
        "02_back.png|$SPIKES In this back view the crest runs down the centre of the nape: move the spikes off the outer edges of the neck onto one row down the middle of the back of the head and the nape. Change nothing else."
    ;;
serp_c)
    FIX="(1) Remove the orange speckles and thin orange lines across the back and neck scales: those scales get the same green / teal / blue / violet scale colour as the scales around them. (2) Paint ONE row of small orange-red dorsal points (short pointed spine markings, like Maestro's reference, input 6) along the top midline of the back, from behind the head down the body, evenly spaced, getting smaller toward the tail; paint them inside the existing outline. (3) Tone down the hard white specular highlights on the belly scales to soft, low sheen, so the belly reads as coloured scales rather than glossy white spots. Leave the head, eyes, mouth, wings and the colour gradient as they are."
    exec bash $S/l1_fix_edit.sh rob_serpentfly_claude tier_c fix1 "$N/xm1030/standing_views.png" \
        "00_three_quarter.png|$FIX" "01_front.png|$FIX In this front view the back is hidden: do only (1) and (3) on what is visible, and no dorsal points unless the top of the neck shows." \
        "02_back.png|$FIX In this back view the dorsal row runs straight down the centre of the body." \
        "03_left.png|$FIX" "04_right.png|$FIX"
    ;;
esac
