#!/bin/bash
# clip_round.sh <clip> ...: rebuild those clips, then panel.py, gate.py and cover.py on them. In the background; ends with "fin" in work/logs/clip_round.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; L=$P/work/logs; exec > $L/clip_round.txt 2>&1; export OMP_NUM_THREADS=5
python3 -B $P/scripts/clips.py "$@" > $L/clips_all.txt 2>&1 || { tail -5 $L/clips_all.txt; echo "fin 1"; exit 1; }
export OMP_NUM_THREADS=2; python3 -B $P/scripts/panel.py "$@" > $L/panel.txt 2>&1 & python3 -B $P/scripts/gate.py "$@" > $L/inside.txt 2>&1 & python3 -B $P/scripts/cover.py > $L/cover.txt 2>&1 & wait
grep -E "^[A-Z][a-z]+ [0-9]|end gap" $L/clips_all.txt | cut -c1-150; sed 's/np.float64(\([0-9.]*\))/\1/g' $L/panel.txt $L/inside.txt | cut -c1-900; cat $L/cover.txt; echo "fin 0"
