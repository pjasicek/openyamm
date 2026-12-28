#!/usr/bin/env bash
# bank.sh <tag> <glb>: exact frames of Death on the sloping beach in the game (each frame frozen as its own clip) -> review/ingame/bank_<tag>/
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m612_opus; M=worlds/mm8/models; T=$P/work/reduce/mount/bank_$1; export LOCAL=1 TMPDIR=$P/work/tmp; [[ -n ${WAVE_HEAVY:-} ]] || exec bash $P/../opus_wave/wave_heavy.sh h 8 bash $0 "$@"
mkdir -p $T/source/$M $T/cooked/$M; python3 - $2 $T/source/$M/mm8_m612.glb <<'Y'
import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts/reduce'); from glblib import Glb
g = Glb(sys.argv[1]); g.freeze({f'F{k:02d}': ('Death', k / 30) for k in range(3, 19)}); g.write(sys.argv[2])
Y
python3 -B $R/tools/cook_models.py --profile desktop --source $T/source --output $T/cooked --only $M/mm8_m612.glb | tail -1; cp --remove-destination $P/work/cand/actors_mm8.yml $T/cooked/$M/actors.yml
python3 -B $P/scripts/ingame.py $P bank_$1 --world mm8 --ids 160,161,162 --cand --mount $T/cooked --clip $(seq -f 'F%02.0f' -s, 3 18) 2>&1 | tail -1; echo BANK $1
