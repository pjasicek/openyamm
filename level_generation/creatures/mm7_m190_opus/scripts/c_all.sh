# everything from the body on: hands, model, low, rig, clips, gate, export, checks, pictures
D=$(dirname $0); source $D/env.sh; cd $P; [ "$1" ] || { TAIL=60 B body.py | grep "round 8\|angles\|thumb\|rror"; TAIL=5 B ../work/tmp/gripview.py | grep rror; B parts.py | grep -i "rror"; } > work/logs/body.log 2>&1
if [ "$1" = rig ]; then { B rig_mesh.py | grep "RIG\|rror"; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh; } > work/logs/full.log 2>&1; else bash $D/c_full.sh > work/logs/full.log 2>&1; fi; python3 scripts/stretch.py > work/logs/stretch.log 2>&1
../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py 2>/dev/null
TAIL=80 B see_through.py $P/work/clay.glb > work/logs/see.log & bash $D/c_stopa.sh > work/logs/stopa.log 2>&1 & wait
bash $D/c_view.sh skirt_check zoom=.95,1.15,.62 Sprint:front:.27,.30,.333,.367 Sprint:tqr:.27,.30,.333,.367 Running:front:0,.23,.467,.50 Walk2:front:.03,.1,.4,.5 Attack:tqr:.64,.75,.85,.95 Death:front:.70,.767,.833,.867 > $P/work/logs/skirtview.log 2>&1
TAIL=5 B ../work/tmp/dead.py | grep -i rror || true
