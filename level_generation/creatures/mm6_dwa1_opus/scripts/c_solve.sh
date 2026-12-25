source $(dirname $0)/env.sh      # c_solve.sh [weights]: full solve of the clips; with weights: solve, tunic shares on the poses, solve again
GP=$P/../claude_shared/gltf_venv/bin/python
if [ "$1" = weights ]; then B rig_mesh.py | cut -c1-200; date; bash $P/scripts/c_clips.sh full; date; $GP $P/scripts/tunic_weights.py; fi
bash $P/scripts/c_clips.sh full; date; python3 $P/scripts/stretch.py; exit 0
