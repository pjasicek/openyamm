#!/usr/bin/env bash
# paint.sh [skin|all|glb]: skin (default): work/stage -> skinlay.py (scales, muscles, face, colours; scales.json) -> work/maps -> export/mm8_m612.glb with the three tiers. all: the painted views first (merge.py, compose.py -> work/stage). glb: maps stay, only the model is written again. Up to 16 GB.
set -euo pipefail; B=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$B/mm8_m612_opus; V="$B/claude_shared/gltf_venv/bin/python -W ignore"; mkdir -p $P/work/maps
if [[ ${1:-skin} == all || ( ${1:-skin} == skin && ! -f $P/work/stage/Body.npz ) ]]; then for w in Head Body; do $V $P/scripts/merge.py $w > $P/work/logs/merge_$w.txt; done; LOCAL=1 bash $B/opus_wave/wave_heavy.sh h 12 $V $P/scripts/compose.py > $P/work/logs/compose.txt; fi
if [[ ${1:-skin} != glb ]]; then LOCAL=1 bash $B/opus_wave/wave_heavy.sh h 16 $V $P/scripts/skinlay.py > $P/work/logs/skinlay.txt; fi
$V $P/scripts/export.py $P/work/lod0_base.glb | tail -1; python3 -B $B/claude_shared/region_variants.py $P/work/lod0_base.glb $P/export/mm8_m612.glb $P/work/maps/ramps.json | tail -1
python3 $P/scripts/tiermaps.py | tail -1; ls -la $P/export/mm8_m612.glb
