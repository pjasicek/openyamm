#!/usr/bin/env bash
# quick.sh <film script in work/tmp> : shape2 (+ weights2, clips2 when there) -> mouth -> export to work/try.glb (tier A colours only), then the film. No paint, export/ stays as it is.
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; cd $P
$P/pl shape2.py > work/logs/shape2.txt 2>&1 || { tail -5 work/logs/shape2.txt; exit 1; }
for s in clips2 weights2; do [ -e scripts/$s.py ] && { LIM=600 $P/pl $s.py > work/logs/$s.txt 2>&1 || { tail -5 work/logs/$s.txt; exit 1; }; }; done
$P/pl mouth.py > work/logs/mouth.txt 2>&1 || { tail -5 work/logs/mouth.txt; exit 1; }
$V scripts/export.py $P/work/try_base.glb $P/work/try_rock.glb > work/logs/try.txt; python3 -B $P/../claude_shared/region_variants.py $P/work/try_base.glb $P/work/try.glb $P/work/maps/ramps.json | tail -1 | cut -c1-100
[ -n "$1" ] && $P/pl ../work/tmp/$1
