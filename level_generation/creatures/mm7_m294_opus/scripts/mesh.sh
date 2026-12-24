#!/bin/bash
# game mesh, weights and the tucked sleeve in one go (needs work/clips.npz of an earlier run for the tuck)
D=$(cd "$(dirname "$0")/.." && pwd); export T=${T:-4}
"$D/py" low.py notuck > /dev/null && "$D/py" rig_mesh.py > /dev/null && "$D/py" tuck.py new && "$D/py" low.py | tail -n 1 && "$D/py" rig_mesh.py
