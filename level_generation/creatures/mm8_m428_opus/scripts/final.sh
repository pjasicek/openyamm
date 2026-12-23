#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# after low.py: rig, all clips, gates, holes, STOP A pictures, shared gates
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}
$S/bl.sh rig_mesh.py | grep RIG; $S/anim.sh; TAIL=70 LIMIT=900 $S/bl.sh see.py > $P/work/logs/see_final & $S/stop_a.sh; $S/gates.sh | tail -4; wait; head -24 $P/work/logs/see_final
