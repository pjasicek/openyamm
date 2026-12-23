# a few clips alone: c_only.sh Running,Sprint  solves them, runs the gate on them, belt and corpse; logs/only.log
D=$(dirname $0); source $D/env.sh; cd $P; export ONLY=$1
{ ../claude_shared/gltf_venv/bin/python -W ignore scripts/clips.py 2>&1 | grep -v Runtime | grep -i "error\|line\|elbow\|death\|^${1//,/\\|^}" | cut -c1-420; export TAIL=60 TH=2; printf "%s\n" ${1//,/ } | xargs -P 6 -I{} sh -c "/snap/bin/blender --background --factory-startup --threads 2 --python scripts/gate.py -- {} > work/logs/g_{}.log 2>&1"
for k in ${1//,/ }; do grep "^==\|^   \|Error" work/logs/g_$k.log | cut -c1-300; done; python3 scripts/beltview.py Running Sprint; ../claude_shared/gltf_venv/bin/python work/tmp/corpse.py 2>/dev/null | sed 's/np.str_//g' | tail -1; } > work/logs/only.log 2>&1
