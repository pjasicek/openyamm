#!/bin/bash
# Lane L1 batch 2, 2026-12-10: the corrective regenerations (run3) of the R views that failed the outline gate,
# in parallel. Causes (gate sheets): the brief's mappings removed base geometry (goblin spikes and boots, the
# Recruit's spikes and scarf), the Prophet's back mantle was drawn narrower, the Devotee's 04 robe back wider.
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
GOB="Keep every spike of the base exactly where and as large as it is (the spiked pauldron, the bracers' and greaves' spikes): paint them as dull dark iron spikes on brown leather. Keep the boots' full outline: paint them as worn brown leather boots with wrapped straps (NOT bare feet, which are smaller than the boot geometry). Keep the helmet crest and hair outline exactly (the crest area becomes his long black hair or the tier's helmet crest)."
bash $S/l1_r_fix.sh brute_goblin . xm1073 "TIER A Brute Goblin" "$GOB" 01_front 02_back 03_left 04_right > /dev/null 2>&1 &
sleep 2
bash $S/l1_r_fix.sh brute_goblin tier_b xm1074 "TIER B Raider Goblin" "$GOB" 03_left 04_right > /dev/null 2>&1 &
sleep 2
bash $S/l1_r_fix.sh recruit . xm1059 "TIER A Recruit" "Keep every spike of the base exactly (the spiked shoulder yoke and the spiked bracers): paint them as dark iron spikes on black leather. Keep the green scarf's full volume around the neck: paint it as a thick dark brown leather neck wrap, not bare skin. Keep the sword hilt over the back and the dagger at the hip exactly as the base draws them (same place and size). The jacket's sleeves become bare arms only inside the sleeve outline." 01_front 02_back 03_left 04_right > /dev/null 2>&1 &
sleep 2
bash $S/l1_r_fix.sh prophet . xm1021 "Prophet of Baa" "Keep the base's golden shoulder cape at its FULL width and length in the back view (its outer edges at the same pixels as the base: the current draft drew it narrower); the halo disc covers the back of the head as in the current draft; the crown rays are not drawn." 02_back > /dev/null 2>&1 &
sleep 2
bash $S/l1_r_fix.sh devotee . xm1019 "Devotee of Baa" "Keep the robe's back edge, hem and the shoes exactly at the base's pixels in this side view (the current draft's robe bulges out at the back and its hem is shifted)." 04_right > /dev/null 2>&1 &
wait
echo "run3 batch done"
