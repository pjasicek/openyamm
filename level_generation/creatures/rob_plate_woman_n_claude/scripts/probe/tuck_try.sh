#!/usr/bin/env bash
# neck_tuck_c.py on v7's tier C export, before/after slices and clay views. Usage: tuck_try.sh <name> [tuck args]
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
n="$1"; shift
python3 $P/scripts/neck_tuck_c.py $P/work/pwc_tex_v7.glb $P/work/probe/tuck_$n.glb "$@"
python3 $P/scripts/probe/glb2npz.py $P/work/pwc_tex_v7.glb $P/work/probe/tuck_before.npz
python3 $P/scripts/probe/glb2npz.py $P/work/probe/tuck_$n.glb $P/work/probe/tuck_$n.npz
python3 $P/scripts/probe/neck_slice.py $P/work/probe/tuck_$n.npz $P/scripts/probe/slice_$n.png
python3 $P/scripts/probe/neck_zoom.py $P/work/probe/tuck_$n.npz $P/scripts/probe/zoom_$n.png
