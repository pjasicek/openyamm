#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# everything from the body to the STOP A pictures and the shared gates; log on stdout
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts
$S/bl.sh body.py | tail -2; $S/bl.sh skirt.py | tail -1; $S/chain.sh | tail -4; $S/all.sh; $S/stop_a.sh; $S/gates.sh
