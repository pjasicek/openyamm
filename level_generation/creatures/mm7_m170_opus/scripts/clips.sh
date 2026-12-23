#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/work/tmp; mkdir -p "$TMPDIR"
# clips.sh [clip ...]: Standing first (new when it is named or missing), then the clips side by side, then work/clips.npz put together.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; PY="$D/../claude_shared/gltf_venv/bin/python -W ignore"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
C="$*"; [ -n "$C" ] || C="Standing Attack Shoot Cast Hit Fidget Walk Run Death"
if [[ " $C " == *" Standing "* ]]; then $PY $D/scripts/clips.py Standing > $D/work/logs/clip_Standing.log 2>&1 || { tail -5 $D/work/logs/clip_Standing.log; exit 1; }; fi
X=$(mktemp); for c in $C; do [ $c = Standing ] || ( $PY $D/scripts/clips.py $c > $D/work/logs/clip_$c.log 2>&1 || echo $c >> $X ) & done; wait
if [ -s $X ]; then echo "FAILED: $(tr "\n" " " < $X)"; for c in $(cat $X); do tail -3 $D/work/logs/clip_$c.log; done; exit 1; fi
$PY $D/scripts/clips_join.py; for c in $C; do grep -v pelvis $D/work/logs/clip_$c.log | tail -4 | cut -c1-460; done
