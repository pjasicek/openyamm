#!/usr/bin/env bash
# Dragon: Maestro region colours, stand frame a, view 2 (side): wings = upper box, body = lower box, hue filters.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
mc=$repo/level_generation/creatures/rob_rat_claude/scripts/maestro_colours.py
n=$repo/level_generation/creatures/rise_of_baa/native
s() { python3 $mc $n/$1/stand/$1sa2.png "${@:2}"; }
echo "== a xm1025 Venom"
s xm1025 wing=150,0,340,135 body=0,170,360,330:30,80,0,1,0,1 spines=0,170,360,330:90,150,0.5,1,0.3,1
s xm1025 --darkest=0.5 body_dark=0,170,360,330:30,80,0,1,0,1
echo "== b xm1026 Frost"
s xm1026 wing=150,0,340,135 body=0,170,330,330:190,230,0.3,1,0,1 frill=230,130,330,170:250,320,0.2,1,0.2,1 belly=0,170,330,330:0,360,0,0.3,0.3,1
s xm1026 --darkest=0.5 body_dark=0,170,330,330:190,230,0.3,1,0,1
echo "== c xm1027 Inferno"
s xm1027 wing=150,0,360,150:250,320,0.2,1,0,1 bones=150,0,360,150:330,20,0.4,1,0.2,1 body=0,170,360,334:340,20,0.5,1,0,1 belly=0,170,360,334:40,90,0.3,1,0.2,1 spines=0,170,360,334:15,40,0.3,1,0.4,1
s xm1027 --darkest=0.5 body_dark=0,170,360,334:340,20,0.5,1,0,1
echo "== d xm1431 Rotting"
s xm1431 wing=150,0,370,140:0,360,0,0.25,0.3,1 bones=150,0,370,140:45,70,0.4,1,0.2,1 body=0,160,370,326:45,70,0.4,1,0,1
s xm1431 --darkest=0.5 body_dark=0,160,370,326:45,70,0.4,1,0,1
echo "== e xm1432 Void"
s xm1432 wing=150,0,356,150:220,290,0.15,1,0,1 body=0,170,356,326 belly=0,170,356,326:40,80,0.3,1,0.15,1
s xm1432 --darkest=0.5 body_dark=0,170,356,326
echo "== f xm1262 Ashen (views 2 and 0)"
s xm1262 all=0,0,614,367 dark=0,0,614,367:0,360,0,1,0,0.3 light=0,0,614,367:0,360,0,1,0.5,1
python3 $mc $n/xm1262/stand/xm1262sa0.png wings=0,0,510,250 body=150,250,360,367:0,360,0,1,0.4,1
