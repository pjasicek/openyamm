#!/usr/bin/env bash
# lods.sh [level ...]: far levels and tiers -> export/mm7_m222.glb (about 3 minutes; under the shared job cap), then the old clip names for published mods: Walk2 plays Walking, Jog plays Running. LODOUT=<file>: another output
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=6 PYTHONPATH=$P/scripts LODOUT=${LODOUT:-$P/export/mm7_m222.glb}
"$P/../opus_wave/heavy3.sh" 10 "$P/../lod_repair_claude/venv/bin/python" -W ignore -B "$P/scripts/lods.py" "$@" || exit 1
A="python3 -B $P/../claude_shared/add_clip_alias.py"; t=$P/work/tmp/alias_$$
$A "$LODOUT" "$t.1.glb" Walking Walk2 && $A "$t.1.glb" "$t.2.glb" Running Jog && mv "$t.2.glb" "$LODOUT" && unlink "$t.1.glb"
