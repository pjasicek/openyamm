#!/usr/bin/env bash
# paint.sh [maps|grade|glb]: painted views -> maps -> export/mm8_m520.glb with the three tiers, and its boulder. grade: merge.py stays; glb: the maps stay too. compose.py needs up to 9 GB.
set -euo pipefail; B=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$B/mm8_m520_opus; V="$B/claude_shared/gltf_venv/bin/python -W ignore"; mkdir -p $P/work/maps $P/export
if [[ ${1:-maps} != glb ]]; then [[ ${1:-maps} == grade ]] || for w in Head Body Trim Rock; do $V $P/scripts/merge.py $w > $P/work/logs/merge_$w.txt; done; LOCAL=1 bash $B/opus_wave/wave_heavy.sh h 12 $V $P/scripts/compose.py > $P/work/logs/compose.txt; fi
$V $P/scripts/mouth_paint.py; $V $P/scripts/export.py $P/work/lod0_base.glb | tail -2; python3 -B $B/claude_shared/region_variants.py $P/work/lod0_base.glb $P/export/mm8_m520.glb $P/work/maps/ramps.json | tail -1
$V $P/scripts/tiermaps.py | tail -1; ls -la $P/export/*.glb
