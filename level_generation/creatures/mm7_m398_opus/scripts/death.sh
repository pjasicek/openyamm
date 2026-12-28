#!/bin/bash
# death.sh [views] [step]: throw-back, simulation, joints, GLB, film
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus/scripts; P=$S/..
bash $S/g.sh clips.py DeathIn | tail -1; LOCAL=1 bash $S/bl.sh death_sim.py | tail -40; bash $S/g.sh clips.py Death -- export.py x $P/work/export/mm7_m398.glb | grep -E "death|fastest|Death|WROTE|Error"; bash $S/film.sh Death ${1:-0:6,270:3} ${2:-3}
