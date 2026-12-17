#!/usr/bin/env bash
# Maestro colours for the serpentfly tiers (stand frame a, view 2 side; x1.3 printed by maestro_colours.py).
repo=/home/pjasicek/github/OpenYAMM
mc=$repo/level_generation/creatures/rob_rat_claude/scripts/maestro_colours.py
n=$repo/level_generation/creatures/rise_of_baa/native
for s in xm1028 xm1029; do
  f=$n/$s/stand/${s}sa2.png
  echo "== $s mean"
  python3 "$mc" "$f" body=100,185,175,455:0,360,0.15,1,0.05,1 head=200,140,250,180:0,360,0.2,1,0.1,1 wing=95,0,215,155:0,360,0,1,0.5,1
  echo "== $s darkest 0.5"
  python3 "$mc" "$f" --darkest=0.5 body=100,185,175,455:0,360,0.15,1,0.05,1 head=200,140,250,180:0,360,0.2,1,0.1,1 wing=95,0,215,155:0,360,0,1,0.5,1
done
f=$n/xm1030/stand/xm1030sa2.png
echo "== xm1030 mean"
python3 "$mc" "$f" green=75,185,140,320:60,170,0.2,1,0.05,1 blue=80,340,140,430:200,260,0.2,1,0.05,1 purple=40,430,120,465:260,320,0.2,1,0.05,1 head=165,135,212,180:200,320,0.15,1,0.1,1 headall=165,135,212,180 wingcyan=60,0,195,155:170,205,0.2,1,0.6,1 wingband=60,40,195,120:170,220,0.2,1,0,0.6
echo "== xm1030 darkest 0.5"
python3 "$mc" "$f" --darkest=0.5 green=75,185,140,320:60,170,0.2,1,0.05,1 blue=80,340,140,430:200,260,0.2,1,0.05,1 purple=40,430,120,465:260,320,0.2,1,0.05,1 head=165,135,212,180:200,320,0.15,1,0.1,1
