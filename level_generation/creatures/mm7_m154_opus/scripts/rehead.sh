#!/usr/bin/env bash
# rehead.sh: after a change of the head's game mesh (low.py): rig, clips, Head UVs (partuv, 5 minutes), bake, projection of the painted face. The body's frozen UVs and paint stay.
P=$(realpath "$(dirname "$0")/.."); export HERE=1
TAIL=4 bash $P/scripts/bl.sh "low.py" "rig_mesh.py" "py:clips.py" "py:normals.py Body" || exit 1
TAIL=40 bash $P/scripts/bl.sh "uv.py Head" > $P/work/logs/uv_h.txt 2>&1 || exit 2
cp $P/work/geo_Head.npz $P/work/uv_Head.blend $P/work/rig.npz $P/work/low.blend $P/work/high.blend $P/work/geo_Body.npz $P/work/frozen/
TAIL=30 bash $P/scripts/bl.sh "py:normals.py Head" "bake.py Head" "py:fix_normal.py Head" "py:flat.py Head" > $P/work/logs/head_bake.txt 2>&1 || exit 3
bash $P/scripts/project.sh face; grep "^UV\|Skin  " $P/work/logs/uv_h.txt
