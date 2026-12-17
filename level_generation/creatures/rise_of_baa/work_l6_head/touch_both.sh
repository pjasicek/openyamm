#!/usr/bin/env bash
# Lane L6: the coordinator's one-try head paint touches (2026-12-11): devotee (yellow off the nose tip and round the
# eyes) and prophet (eyes stare), each through the full promotion (head paint with l6_head_touch.py, build, far-LOD
# repair with grip_fix.sh, grip gate, reshoot, gates, vs Maestro, facts, row). The touched-before exports are kept.
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l6_head
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for f in devotee prophet; do
    [ -f "$C/rob_${f}_claude/work/before/rob_${f}_pre_touch.glb" ] || \
        cp -p "$C/rob_${f}_claude/export/rob_$f.glb" "$C/rob_${f}_claude/work/before/rob_${f}_pre_touch.glb"
done
bash $W/promote_one.sh devotee 2b5b383759b74adc9942cbf2a99ecf87 a a a a a a devotee a=xm1019
bash $W/promote_one.sh prophet c8653e63de0a47fdbc5429ed100811ae a a a a a a - a=xm1021
echo "== touches done $(date +%T)"
