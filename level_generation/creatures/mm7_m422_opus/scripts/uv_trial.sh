#!/usr/bin/env bash
# uv_trial.sh: quick unwraps of head and body at the same time (work/trial_*); the real, frozen run is uv.py <set> without "quick"
S=$(dirname "$(realpath "$0")"); C=$S/../..
for s in Head Body; do bash $C/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --python-exit-code 1 -t 6 -P $S/uv.py -- $s quick > $S/../work/logs/uv_$s.log 2>&1 & done; wait
for s in Head Body; do grep "^UV \|^GEO\|FALLBACK\|rror" $S/../work/logs/uv_$s.log | cut -c1-700; done
