#!/bin/bash
# audition.sh <donor keys,>: the donors' blows on his body, every second frame, from the victim's eyes and three-quarter -> work/film/audition/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus; S=$P/scripts
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 6 "$0" "$@"; fi
bash $S/g.sh clips.py audition=$1 out=work/aud.npz -- export.py x $P/work/tmp/aud.glb $P/work/aud.npz | grep -E "Error|WROTE"; mkdir -p $P/work/film/audition
for v in ${VIEWS:-0:6 35:12}; do /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P $P/../opus_wave/leadf_film.py -- $P/work/tmp/aud.glb $P/work/film/audition $1 3 $v $P/work/export/mm7_m398_sword_opus.glb Sword 2>&1 | grep -E "SHEET|Error" & done; wait
