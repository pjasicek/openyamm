#!/usr/bin/env bash
# Ledger lines for the C visor fix and the install (2026-12-11).
L=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/LEDGER.md
echo "- 2026-12-11: L10 (rob_L10b) plate woman C visor fix (orchestrator's v8 review): head_set_pw.py C SPLIT, the head_v8 masters' face only on the inner head mesh, the helm and visor plates gold/steel from the masters' metal pixels; C rebuilt as v8, gates unchanged (grip PASS, skirt PASS, LOD1 0, viewer check 0). 0 credits." >> $L
echo "- 2026-12-11: rob_plate_woman INSTALLED by L10 (rob_L10b; orchestrator: \"install rob_plate_woman\"): N model v8, engine sources rob_plate_woman.glb 96689e8e…, rob_plate_woman_b.glb e980e528…, rob_plate_woman_c.glb 21bade9f…, swords 02530f9e…/c3eb6153…/0d136a89…, cooked with the normal sidecars; binding block L10 plate_woman replaces L7's R block (scale 77.4, height 142, radius 43); composite row plate_woman_n, check_composite exit 0; validation 1,378 descriptors on 416 models, 0 refused. L7's R rob_plate_woman (rob_plate_woman_claude, row plate_woman) is SUPERSEDED. Meshy 45 credits in all. Lease released." >> $L
tail -2 $L | cut -c1-120
