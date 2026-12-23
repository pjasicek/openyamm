# clips.py, then the mesh gate, one process per clip; [strips] also draws the strips
source $(dirname $0)/env.sh; cd $P; [ "$1" = nogen ] || ../claude_shared/gltf_venv/bin/python -W ignore scripts/clips.py 2>&1 | grep -v Runtime | grep -i "error\|line\|skirt\|pelvis\|thumb\|death" | sed "s/'step.*skirt/ skirt/" | cut -c1-300
export TAIL=60; TH=2; printf "%s\n" Standing Walk2 Running Sprint Attack Hit Fidget Death Dead | xargs -P 6 -I{} sh -c "/snap/bin/blender --background --factory-startup --threads 2 --python scripts/gate.py -- {} > work/logs/g_{}.log 2>&1"
grep "^rest\|^GRIP" work/logs/g_Standing.log; for k in Standing Walk2 Running Sprint Attack Hit Fidget Death Dead; do grep "^==\|^   \|Error" work/logs/g_$k.log | cut -c1-460; done
