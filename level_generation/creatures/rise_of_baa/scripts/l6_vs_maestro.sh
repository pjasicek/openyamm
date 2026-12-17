#!/usr/bin/env bash
# Lane L6: review/vs_maestro_<t>.png per tier: Maestro's native stand frames 0, 2, 4 (front, side, back) beside our
# vm_<t>_front/right/back shots. Usage: l6_vs_maestro.sh <family> <tier>=<maestro id> [...]
f=$1
shift
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_${f}_claude/review
N=$C/rise_of_baa/native
for spec in "$@"; do
  t=${spec%%=*}
  m=${spec#*=}
  python3 $C/rise_of_baa/scripts/shots_sheet.py $P/vs_maestro_$t.png 6 300 \
      $N/$m/stand/${m}sa0.png $P/shots/vm_${t}_front.png $N/$m/stand/${m}sa2.png $P/shots/vm_${t}_right.png \
      $N/$m/stand/${m}sa4.png $P/shots/vm_${t}_back.png
done
