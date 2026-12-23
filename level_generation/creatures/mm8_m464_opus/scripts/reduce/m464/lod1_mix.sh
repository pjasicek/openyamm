#!/usr/bin/env bash
# lod1_mix.sh <base.glb> <out.glb>: LOD1 of the townswoman: hands, jacket, collar, top and trousers (the installed ones showed a dark slit down the right thigh: UVs outside their chart) from lod0.py (m464/lod1_mix.json), all other parts as installed before, never-shown faces out
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; S=$P/scripts/reduce; C=$P/work/reduce; W=$C/build2; mkdir -p $W; PY=$P/../claude_shared/gltf_venv/bin/python; B=$C/before/source/mm8_m464.glb; cp $C/build/parts.npz $S/m464/lod1_mix.json $W/; export OPENBLAS_NUM_THREADS=2
$PY -B $S/lod0.py $B $W/l.glb $W/lod1_mix.json | tail -n 1; python3 -B $S/graft.py $1 $W/a.glb 1=$W/l.glb:0 > /dev/null
T="TabBlack.L TabBlack.Lb TabBlack.R TabBlack.Rb TabGreen.L TabGreen.Lb TabGreen.R TabGreen.Rb TabLow.L TabLow.Lb TabLow.R TabLow.Rb"
$PY -B $S/swap_part.py $B $W/a.glb $W/b.glb 1 $W/parts.npz Hair Head Head.unseen Head.face Eye.L Eye.R Jacket.lining Sole.L Sole.R Sash Sash.lower $T Sleeve.L Sleeve.R Boot.L Boot.R Studs.L Studs.R Heel.L Heel.R | tail -n 1
python3 -B $S/unseen.py $W/b.glb "$2" --levels 1 --all --threads 4
