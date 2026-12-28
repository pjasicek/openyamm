#!/bin/bash
# all.sh: rig, props, every clip, the death's simulation and the GLBs again after a change of the shape
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus/scripts; P=$S/..
rm -f /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus/work/hidden.npz; bash $S/g.sh rig.py all > /dev/null; bash $S/g.sh hidden.py; bash $S/g.sh rig.py | head -1; bash $S/g.sh export_props.py > /dev/null; bash $S/g.sh clips.py | grep -iE "error|^Attack|leg too"; LOCAL=1 bash $S/bl.sh death_sim.py | grep -iE "error|hulls|boot"; bash $S/g.sh clips.py Death -- export.py x $P/work/export/mm7_m398.glb | grep -E "death lowest|^Death|WROTE|Error"
