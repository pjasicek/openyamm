#!/bin/bash
# gear and its preview sheets in one run: ONLY=hair,boots all_gear.sh <views>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus
$P/pl garments.py && $P/pl look_gear.py lo ${1:-head,boot,hips,body} && python3 $P/scripts/montage.py
