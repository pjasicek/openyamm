#!/usr/bin/env bash
# From the garments to the rigged game mesh and clips. all.sh [cloth|tear|parts|low]: where to start (default parts). MESH=skin,hair,vest,trousers,vest lining,trousers lining (triangles before pruning)
D=$(dirname "$(realpath "$0")"); PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; w=${1:-parts}
if [ $w = cloth ]; then { "$D/r.sh" 5 cloth.py vest && "$D/r.sh" 4 tear.py vest; } & { "$D/r.sh" 5 cloth.py trousers && "$D/r.sh" 4 tear.py trousers; } & wait; fi
if [ $w = tear ]; then "$D/r.sh" 4 tear.py vest & "$D/r.sh" 4 tear.py trousers & wait; fi
if [ $w != low ]; then "$D/r.sh" 4 parts.py && "$D/r.sh" 5 high.py || exit 1; { "$D/r.sh" 4 shot.py "$D/../work/high.blend" "$D/../review/high_body.png" views=front,tq,left,back res=1000 & }; fi
"$D/r.sh" 5 low.py ${MESH:-} && "$D/r.sh" 4 rig_mesh.py && $PY "$D/clips.py" 2>&1 | grep -v prefix; if [ -z "${NOSEE:-}" ]; then TAIL=40 "$D/r.sh" 5 see.py prune; fi; wait
