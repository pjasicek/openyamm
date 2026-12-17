#!/usr/bin/env bash
# Lane L6: servant and devotee after the far-LOD repair: viewer and shots from the export, then the install gates;
# then the crossbowman's far-LOD repair.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in "servant 67189d5cb3c743fdbbd677aed32b466a" "devotee 2b5b383759b74adc9942cbf2a99ecf87"; do
  set -- $spec
  echo "== $1 reshoot"
  NOBUILD=1 bash $S/l6_reshoot.sh "$1" "$2" a a a a a 2>&1 | tail -2
  echo "== $1 gates"
  bash $S/heavyslot.sh 16 bash $S/l6_gates.sh "$1" "$2"
done
echo "== crossbowman lod"
bash $S/heavyslot.sh 16 bash $S/l6_lod.sh crossbowman 2>&1 | tail -4
echo "exit"
