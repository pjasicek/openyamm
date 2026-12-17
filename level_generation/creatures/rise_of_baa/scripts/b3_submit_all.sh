#!/usr/bin/env bash
# Lane B3 (T2R): submit the lane's remaining prepared retextures after the angel pilot unlock (lane cap 130 credits:
# drake 10 (done first), dragon 30, earth elemental 20, zombie 40, skeleton bodies 30). Families one after another;
# each family's log in <project>/work/b3_submit.log.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
bash $S/b3_submit.sh dragon retexture_body_a retexture_wings_a retexture_head_a > $C/rob_dragon_claude/work/b3_submit.log 2>&1
echo "dragon exit $?"
bash $S/b3_submit.sh earth_elemental retexture_body_a retexture_body_c > $C/rob_earth_elemental_claude/work/b3_submit.log 2>&1
echo "earth_elemental exit $?"
bash $S/b3_submit.sh zombie retexture_body_a retexture_body_b retexture_head_a retexture_head_b > $C/rob_zombie_claude/work/b3_submit.log 2>&1
echo "zombie exit $?"
bash $S/b3_submit.sh skeleton retexture_body_a retexture_body_b retexture_body_c > $C/rob_skeleton_claude/work/b3_submit.log 2>&1
echo "skeleton exit $?"
