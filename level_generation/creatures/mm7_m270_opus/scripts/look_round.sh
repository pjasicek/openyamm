#!/bin/bash
# look_round.sh ["<run> <ingame options>" ...]: compose, export, cook the candidate, then the game runs. In the background; ends with "fin" in work/logs/look.txt
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; exec > $P/work/logs/look.txt 2>&1
python3 -B $P/scripts/compose.py && $C/claude_shared/gltf_venv/bin/python $P/scripts/export.py | tail -1 && $P/scripts/candidate.sh | grep -v oytex && { [ $# = 0 ] || $P/scripts/game_round.sh "$@"; }; echo "fin $?"
