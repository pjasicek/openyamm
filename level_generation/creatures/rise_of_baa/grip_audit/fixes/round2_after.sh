#!/usr/bin/env bash
# Grip fixes, round 2: fix_list.tsv rows pointed at the curled-thumb solves (wraith v2, troll v3, corrupted angel v2,
# crusader v2) and the zombie A/B round the thinned forearm (fist_ab_v3 + forearm_thin0.5), then gates, checks and
# before/after sheets of each (after.sh), one after the other.
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes
L=$F/fix_list.tsv
sed -i 's|rob_wraith_claude/work/grip/fist_v1.glb|rob_wraith_claude/work/grip/fist_v2.glb|' "$L"
sed -i 's|rob_troll_claude/work/grip/fist_v2.glb|rob_troll_claude/work/grip/fist_v3.glb|' "$L"
sed -i 's|rob_corrupted_angel_claude/work/grip/fist_v1.glb|rob_corrupted_angel_claude/work/grip/fist_v2.glb|' "$L"
grep -q '^crusader_after' "$L" || printf 'crusader_after\tfix\trob_crusader (fix)\tsword (mm6_kni_sword)\tR\tlevel_generation/creatures/rob_crusader_claude/work/grip/fist_v2.glb\tassets_source/worlds/mm6/models/mm6_kni_sword.glb\tSword\n' >> "$L"
grep -q '^zombie_ab_after' "$L" || printf 'zombie_ab_after\tfix\trob_zombie A/B (fix)\tforearm club, thinned at the hand\tL\tlevel_generation/creatures/rob_zombie_claude/work/grip/fist_ab_v3.glb\tlevel_generation/creatures/rob_zombie_claude/work/grip/forearm_thin0.5.glb\tSword\n' >> "$L"
cut -f1,6,7 "$L"
run() {
    bash "$F/after.sh" "$@" > "$F/$2.log" 2>&1
    echo "== $2"
    grep -v "prop in body\|L: hand\|^CHAINS" "$F/$2.log"
    diff "$F/$2/prop_body_before.log" "$F/$2/prop_body_after.log"
    diff <(sed 's/fingers \[[^]]*\]//g' "$F/$2/arm_hand_before.log") <(sed 's/fingers \[[^]]*\]//g' "$F/$2/arm_hand_after.log")
}
run wraith wraith_after rob_wraith_claude Dagger B_R_Hand L=_L_ R=_R_
run troll troll_after rob_troll_claude Club B_R_Hand L=_L_ R=_R_
run corrupted_angel corrupted_angel_after rob_corrupted_angel_claude Sword B_R_Hand L=_L_ R=_R_
run crusader crusader_after rob_crusader_claude Sword B_R_Hand L=_L_ R=_R_
run zombie_ab zombie_ab_after rob_zombie_claude Sword B_L_Hand L=_L_ R=_R_
