#!/bin/bash
# Only the Attack anew (attack2.py, attack2.json), all other clips stay: body, mantle, strips, frozen clips. attack.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; L=work/logs
./py attack2.py > $L/attack2.txt 2>&1; grep "ENERGY\|blade deg" $L/attack2.txt; ./py attack_in.py; SUB=16 IT=14 HL=.07 SG=1.3 AL=.35 T=2 ./py cloth2.py Attack > $L/cloth2_Attack.txt; T=6 ./py ssdr_one.py Attack > $L/ssdr_one.txt; ./py cloth_in.py Attack
bash scripts/fit_all.sh Attack | tail -2 | cut -c1-500; ./py strip2.py Attack B > $L/strip_AttackB.txt & (cd $P; KB=.12 DA=6 WD=3 ./py strip2.py Attack F > $L/strip_AttackF.txt) & wait; ./py strip_in.py Attack; ./py freeze.py clips
