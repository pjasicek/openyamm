#!/usr/bin/env bash
# detailed parts (all, or the named ones), game mesh, rig and the pictures of low.blend: rebuild.sh [body] [skirt] [sleeve] [dress] [hair]
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; L=" ${*:-body skirt sleeve dress hair} "
case "$L" in *" body "*) LOCAL=1 $S/bl.sh body.py | tail -1 ;; esac
case "$L" in *" skirt "*) $S/bl.sh skirt.py | tail -2 & ;; esac
case "$L" in *" hair "*) $S/bl.sh hair.py | cut -c1-200 & ;; esac
case "$L" in *" sleeve "*) $S/bl.sh sleeve.py | cut -c1-200 && $S/bl.sh dress.py | tail -2 | cut -c1-200 & ;; *" dress "*) $S/bl.sh dress.py | tail -2 | cut -c1-200 & ;; esac
wait; $S/mesh.sh > $P/work/logs/hm 2>&1; grep -a "LOW\|RIG\|Error" $P/work/logs/hm | cut -c1-600
