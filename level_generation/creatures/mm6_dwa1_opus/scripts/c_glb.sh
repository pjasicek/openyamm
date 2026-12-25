source $(dirname $0)/env.sh      # c_glb.sh: clay GLB and the gates that read a GLB
GP=$P/../claude_shared/gltf_venv/bin/python; CS=$P/../claude_shared; G=$P/work/clay.glb
if [ $G -ot $P/work/rig.npz ] || [ $G -ot $P/work/clips.npz ]; then echo "STALE clay.glb: run scripts/c_export.sh on this PC first (the server's Python cannot load scipy)"; exit 3; fi; echo "-- gait"; $GP $CS/gait_gate.py $G; echo "gait exit $?"; echo "-- check"; $GP $P/../opus_wave/check_glb.py $G | tail -25
echo "-- see through"; RIG=$P/work/rig.npz /snap/bin/blender --background --factory-startup --threads 4 --python $P/scripts/see_through.py -- $G 2>&1 | grep -vE "^Blender|^$|INFO" | tail -60; exit 0
