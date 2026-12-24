#!/usr/bin/env bash
# lods.sh [level ...]: far levels and tiers -> export/mm7_m218.glb (about 3 minutes; under the shared job cap)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=6 PYTHONPATH=$P/scripts
exec "$P/../opus_wave/heavy3.sh" 10 "$P/../lod_repair_claude/venv/bin/python" -W ignore -B "$P/scripts/lods.py" "$@"
