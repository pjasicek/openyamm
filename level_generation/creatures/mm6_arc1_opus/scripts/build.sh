#!/usr/bin/env bash
# build.sh: the whole model from the body on, rig, clips, stretch test; log work/logs/r5.txt. Then stop_a.sh for gates and pictures.
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs
TAIL=60 bash "$D/bl.sh" "body.py" "suit.py" "suit.py out=.010 name=suit_tight" "garments.py" "gear.py" "hair.py" "skin.py" "gusset.py" "high.py" "low.py" "rig_mesh.py" "py:clips.py" "py:cloth.py" "rig_mesh.py" "py:clips.py" "py:stretch.py" > "$L/r5.txt" 2>&1; c=$?
grep -A2 "rror\|LOW\|RIG\|over 2.2\|CLOTH\|-> [1-9]\|File\|arrow path\|short" "$L/r5.txt" | cut -c1-330; exit $c
