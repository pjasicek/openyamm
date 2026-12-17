#!/bin/bash
# Lane L1, 2026-12-10: the Codex region repaints after the texture-copy conform (review round 2 rule), all conformed
# R and V views except the Plague Zombie (its masks are redrawn first). Runs the sessions in parallel through the
# shared Codex slots and waits for all.
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
bash $S/l1_region_edit.sh rob_soldier_claude . region_a $C/rob_soldier_claude/references_hd/00_three_quarter.png \
    "03_left.png|the top and back rim of the polished steel helmet dome; at the front, the helmet's single steel nasal guard (there is only one nasal); the back edge of the grey vertically-quilted gambeson; the edges of the tall red-brown leather boots and their soles" \
    "04_right.png|the top and back rim of the polished steel helmet dome; the back of the grey quilted hood; the back and front edges of the grey vertically-quilted gambeson; the edges of the blue trousers and of the tall red-brown leather boots and soles" > /dev/null 2>&1 &
sleep 2
bash $S/l1_region_edit.sh rob_soldier_claude tier_b region_b $C/rob_soldier_claude/references_hd/tier_b/00_three_quarter.png \
    "01_front.png|around the head: the rim of the polished steel helmet dome and the steel chain-mail coif; the outer edges of the polished steel pauldrons; the outer edges of the royal-blue sleeves with white pinstripes; the fists (bare skin, clenched, with knuckles); the edges of the blue tunic skirt, the blue trousers with the orange stripe and the tall red-brown boots" \
    "02_back.png|the rim of the steel helmet dome and the steel chain-mail coif; the outer edges of the steel pauldrons; the edges of the blue pinstriped sleeves; the fists (bare skin); the edges of the plain blue tunic, the trousers and the tall red-brown boots" \
    "04_right.png|the back of the steel chain-mail coif and helmet; the back edge of the steel pauldron; the edges of the blue pinstriped sleeve, the blue tunic, the trousers and the tall red-brown boots" > /dev/null 2>&1 &
sleep 2
bash $S/l1_region_edit.sh rob_brute_goblin_claude . region_a $C/rob_brute_goblin_claude/references_hd/00_three_quarter.png \
    "04_right.png|the top of the goblin's head beside the black topknot: dark scalp and long black hair strands; the pointed ear tip; the spiked back edge of the brown leather boots" > /dev/null 2>&1 &
sleep 2
bash $S/l1_region_edit.sh rob_brute_goblin_claude tier_b region_b $C/rob_brute_goblin_claude/references_hd/tier_b/00_three_quarter.png \
    "03_left.png|the back of the calf and boot: brown studded leather boot with steel spikes; edges of the leather trousers" \
    "04_right.png|the long black hair hanging behind the neck; the back edge of the green arm and the leather bracer; the edges of the leather boot" > /dev/null 2>&1 &
sleep 2
bash $S/l1_region_edit.sh rob_prophet_claude . region_a $C/rob_prophet_claude/references_hd/00_three_quarter.png \
    "02_back.png|the edges of the long orange-gold robe with the red star pattern at its hem and sides; the bare forearms and hands" > /dev/null 2>&1 &
sleep 2
bash $S/l1_region_edit.sh rob_winged_priest_claude . region_a $C/rob_winged_priest_claude/references_hd/00_three_quarter.png \
    "02_back.png|across the shoulders: the robe's lavender shoulder cape with its folded collar, plain lavender cloth continuing the cape below it (an ornament that was there is a separate model: do NOT draw any crescent or ornament); the outer edges of the long lavender cape and sleeves; the feet in brown leather sandals" \
    "04_right.png|the back edge of the long lavender cape (plain cloth with soft folds) from the shoulder to the hem; the back of the neck and the collar; the brown leather sandals" > /dev/null 2>&1 &
wait
echo all region edits done
