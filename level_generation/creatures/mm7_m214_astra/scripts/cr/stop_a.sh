#!/bin/bash
# everything for STOP A of the Claude round: mesh, clips, grey GLB, gates, pictures
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m214_astra; PY=$C/claude_shared/gltf_venv/bin/python; T=$P/work/tmp
if [ "${1:-}" != checks ]; then      # stop_a.sh checks: only gates and pictures of what is built
$PY $P/scripts/cr/build.py > $T/build.txt
$PY $P/scripts/cr/attack.py > $T/attack.txt
$PY $P/scripts/cr/others.py > $T/others.txt
$PY $P/scripts/cr/carry.py > $T/carry.txt; $PY $P/scripts/cr/tall.py > $T/tall.txt; $PY $P/scripts/cr/clear.py > $T/clear.txt
fi
cp $P/work/cr/clips.npz $P/work/stance.npz
$PY $P/scripts/clay.py | tail -1
bash $C/opus_wave/lane_e.sh server 4 bash $P/scripts/cr/gates.sh > $T/g1.txt 2>&1 &
bash $C/opus_wave/lane_e.sh server 6 bash $P/scripts/cr/holes.sh > $T/holes.txt 2>&1 &
bash $C/opus_wave/lane_e.sh server 8 bash $P/scripts/cr/touch.sh > $T/touch.txt 2>&1 &
$PY $P/scripts/cr/sheets.py head body parts paths > $T/s1.txt &
$PY $P/scripts/cr/sheets.py attack > $T/s2.txt &
$PY $P/scripts/cr/sheets.py clips > $T/s3.txt &
wait
$PY $P/scripts/cr/table.py > $P/work/cr/gates/limb_table.txt; $PY $P/scripts/cr/shot_facts.py > $P/work/cr/gates/shot_facts.txt; $PY $P/scripts/cr/lengths.py > $P/work/cr/gates/lengths.txt; $PY $P/scripts/cr/trunk.py > $P/work/cr/gates/trunk.txt; $PY $P/scripts/cr/bowsize.py > $P/work/cr/gates/bow.txt; $PY $P/scripts/cr/gap.py > $P/work/cr/gates/vest_gap.txt; $PY $P/scripts/cr/poke.py > $P/work/cr/gates/poke.txt; $PY $P/scripts/cr/string_cut.py > $P/work/cr/gates/string_cut.txt
echo all done
