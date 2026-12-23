D=$(dirname $0); source $D/env.sh; { B parts.py; B head.py; } | grep -i "rror\|line"; bash $D/c_full.sh | grep "^LOW\|RIG\|rror\|thumb\|^==\|^   " | cut -c1-420 
cd $P; ../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py 2>/dev/null
TAIL=80 B see_through.py $P/work/clay.glb & bash $D/c_stopa.sh & wait; TAIL=40 B lookgate.py | grep LOOK
