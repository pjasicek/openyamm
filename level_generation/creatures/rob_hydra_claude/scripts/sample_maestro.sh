#!/usr/bin/env bash
# Hydra: Maestro region colours (stand frame a, views 0 and 2) with hue filters, whole-frame boxes.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
mc=$repo/level_generation/creatures/rob_rat_claude/scripts/maestro_colours.py
n=$repo/level_generation/creatures/rise_of_baa/native
for v in 0 2; do
  echo "== xm1088 A view $v"
  python3 $mc $n/xm1088/stand/xm1088sa$v.png --darkest=0.5 body=0,0,400,260:70,170,0.25,1,0,1 neck=0,0,400,260:250,360,0.05,0.6,0.25,1
  python3 $mc $n/xm1088/stand/xm1088sa$v.png body_all=0,0,400,260:70,170,0.25,1,0,1 neck_all=0,0,400,260:250,360,0.05,0.6,0.25,1
  echo "== xm1089 B view $v"
  python3 $mc $n/xm1089/stand/xm1089sa$v.png --darkest=0.5 body=0,0,400,260:70,170,0.25,1,0,1 neck=0,0,400,260:175,215,0.3,1,0.2,1
  python3 $mc $n/xm1089/stand/xm1089sa$v.png body_all=0,0,400,260:70,170,0.25,1,0,1 neck_all=0,0,400,260:175,215,0.3,1,0.2,1 fins=0,0,400,40:0,360,0,0.3,0.4,1
  echo "== xm1090 C view $v"
  python3 $mc $n/xm1090/stand/xm1090sa$v.png --darkest=0.5 body=0,0,400,260:5,40,0.3,1,0,1 neck=0,0,400,260:175,215,0.3,1,0.2,1 wing=0,0,400,260:330,10,0.3,1,0,0.5
  python3 $mc $n/xm1090/stand/xm1090sa$v.png body_all=0,0,400,260:5,40,0.3,1,0,1 neck_all=0,0,400,260:175,215,0.3,1,0.2,1 fins=0,0,400,40:0,360,0,0.3,0.4,1
done
