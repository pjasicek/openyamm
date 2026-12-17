#!/usr/bin/env bash
# Grip fixes: gates and before/after sheets of the two angel fixes (one after the other, as after.sh does them).
A=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes
bash "$A/after.sh" fallen_angel fallen_angel_after rob_fallen_angel_claude Sword B_R_Hand L=_L_ R=_R_ > "$A/fallen_angel_after.log" 2>&1
bash "$A/after.sh" corrupted_angel corrupted_angel_after rob_corrupted_angel_claude Sword B_R_Hand L=_L_ R=_R_ \
    > "$A/corrupted_angel_after.log" 2>&1
for t in fallen_angel_after corrupted_angel_after; do
    echo "== $t"
    grep -v "prop in body\|L: hand\|^CHAINS" "$A/$t.log"
    diff "$A/$t/prop_body_before.log" "$A/$t/prop_body_after.log"
    diff <(sed 's/fingers \[[^]]*\]//g' "$A/$t/arm_hand_before.log" 2>/dev/null) \
         <(sed 's/fingers \[[^]]*\]//g' "$A/$t/arm_hand_after.log" 2>/dev/null)
done
