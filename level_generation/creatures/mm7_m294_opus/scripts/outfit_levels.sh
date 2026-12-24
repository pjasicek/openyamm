#!/usr/bin/env bash
# outfit_levels.sh: the final outfit on every level: work/outfit/final/lod0.glb -> full file with the cape shift -> lighter levels and shadows (kept shapes of work/reduce/keep, shifted copies) and new far maps -> work/outfit/viewer/mm7_m294.glb. About 7 minutes. Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; W=$P/work/outfit/final; S=$P/work/reduce/scripts; K=$P/work/reduce/keep; O=$P/work/reduce/cand/outfit; L=$W/keep; export TMPDIR=$P/work/tmp; mkdir -p $O $L $P/work/outfit/viewer
cp $P/work/before_reduce/export_mm7_m294.glb $W/full0.glb; python3 -B $P/scripts/new_maps.py $W/full0.glb $W/lod0.glb; $P/py cape_shift.py glb $W/full0.glb $W/full.glb
$P/py cape_shift.py glb $K/lods.glb $L/lods.glb; $P/py cape_shift.py shadows $K $L; cp $K/open.npz $L/open.npz; cp $L/lods.glb $L/open.npz $O/
FROM=$W/full.glb MAPS_ONLY=1 bash $S/far.sh outfit '{}' "1 2 3"
$P/../lod_repair_claude/venv/bin/python -W ignore -B $S/shadow.py put $L $O/mm7_m294.glb $W/new.glb; $P/../claude_shared/gltf_venv/bin/python -B $S/info.py $W/new.glb; mv $W/new.glb $P/work/outfit/viewer/mm7_m294.glb
