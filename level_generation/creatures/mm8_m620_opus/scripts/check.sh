#!/usr/bin/env bash
# Motion gate, films and trajectory plot of the current clips.
D=$(dirname "$(realpath "$0")"); PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
TAIL=90 "$D/b.sh" 4 gate.py &
"$D/r.sh" 4 film.py "$D/../review/film" Standing:bsq:3 Walking:bsrRlL:10 Running:bsqrRlL:10 Attack:bs:0+5+10+15+20+22+23+24+25+26+27+28+30+33+37+41+46 Attack:rRlL:0+5+10+15+20+22+23+24+25+26+27+28+30+33+37+41+46 Hit:bsrRlL:10 Fidget:qhHrRlL:12 Death:bsrRlL:12 > /dev/null &
$PY "$D/traj.py" "$D/../review/traj_attack.png" Attack:0.9 2>/dev/null; wait
