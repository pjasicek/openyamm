# the clips are new, the mesh is not: export, see-through, STOP A pictures, and the skirt on its worst frames
D=$(dirname $0); source $D/env.sh; cd $P; bash $D/c_full.sh > work/logs/full.log 2>&1
../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py 2>/dev/null
TAIL=80 B see_through.py $P/work/clay.glb > work/logs/see.log & bash $D/c_stopa.sh > work/logs/stopa.log 2>&1 & wait
bash $D/c_view.sh skirt_check zoom=.95,1.15,.62 Sprint:front:.27,.30,.333,.367 Sprint:tqr:.27,.30,.333,.367 Running:front:0,.23,.467,.50 Walk2:front:.03,.1,.4,.5 Death:front:.70,.767,.833,.867 > $P/work/logs/skirtview.log 2>&1
