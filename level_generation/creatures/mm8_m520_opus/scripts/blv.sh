#!/usr/bin/env bash
# blv.sh <script.py> <args...>: a Blender script of this project as a heavy job (6 GB, 6 threads); LOCAL=1 in front for this PC only
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; s=$1; shift; export TMPDIR=$P/work/tmp
exec bash $P/../opus_wave/wave_heavy.sh h ${CAP:-6} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/$s -- "$@"
