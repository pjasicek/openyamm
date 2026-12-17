#!/usr/bin/env bash
# Maestro colours for the storm elemental tiers (stand frame a, view 0 front; x1.3 printed by maestro_colours.py).
# Torso = shoulders to waist, tail = below the waist; C also without its streaks (sat > 0.25, val < 0.75).
repo=/home/pjasicek/github/OpenYAMM
mc=$repo/level_generation/creatures/rob_rat_claude/scripts/maestro_colours.py
n=$repo/level_generation/creatures/rise_of_baa/native
echo "== xm1034"
python3 "$mc" "$n/xm1034/stand/xm1034sa0.png" torso=10,55,195,180 tail=50,185,150,365
python3 "$mc" "$n/xm1034/stand/xm1034sa0.png" --darkest=0.5 torso=10,55,195,180 tail=50,185,150,365
echo "== xm1035"
python3 "$mc" "$n/xm1035/stand/xm1035sa0.png" torso=10,60,230,200 tail=70,200,170,420
python3 "$mc" "$n/xm1035/stand/xm1035sa0.png" --darkest=0.5 torso=10,60,230,200 tail=70,200,170,420
echo "== xm1036"
python3 "$mc" "$n/xm1036/stand/xm1036sa0.png" torso=0,40,240,200 tail=60,200,170,420 torso_ns=0,40,240,200:0,360,0.25,1,0,0.75 tail_ns=60,200,170,420:0,360,0.25,1,0,0.75 streak=0,40,240,420:0,360,0,0.3,0.75,1 pink=0,40,240,420:280,350,0.15,1,0.6,1
python3 "$mc" "$n/xm1036/stand/xm1036sa0.png" --darkest=0.5 torso=0,40,240,200 tail=60,200,170,420
