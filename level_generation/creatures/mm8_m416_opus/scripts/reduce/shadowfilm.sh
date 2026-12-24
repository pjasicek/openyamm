#!/usr/bin/env bash
# shadowfilm.sh <run> <time> [levels]: ground shadow and body, installed (o0..o3) against new (n0..n3), one shadow level at a time, quality 3, close up, Emerald Island where the ground is flat and light
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; W=$P/work/reduce; T=$W/shadow; G=$W/before/source; b=()
for k in ${3:-0 1 2 3}; do for n in o n; do f=$W/set/mm8_m416.glb; [[ $n == n ]] && f=$T/s.glb; python3 -B $P/scripts/reduce/one_shadow.py $f $k $T/$n$k.glb; b+=("$n$k=$T/$n$k.glb+$G/mm8_m416_crossbow.glb+$G/mm8_m416_bolt.glb+$G/mm8_m416_quiver.glb"); done; done
FILM_TIME=$2 FILM_SPOT=${SPOT:-7out01.odm,11300,3300,97,270} FILM_DO="render grass off" FILM_SET=video.model_shadow_quality=3${LM:+,$LM} bash $P/scripts/reduce/f.sh $1 --lod 0 --size 420 --corpse 520 --poses Standing,Walk,Attack,Death,Dead "${b[@]}"
