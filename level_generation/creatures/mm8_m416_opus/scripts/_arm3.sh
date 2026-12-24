#!/bin/bash
cd "$(dirname "$0")/.."
./py strip.py clips review/inputs/a.png Fidget n=1 frames=36-36 size=.45 res=420 views=60:0,100:0,150:0,20:-20 cull=1 follow=B_L_UpperArm across=1 &
./py strip.py clips review/inputs/b.png Death n=1 frames=30-30 size=.45 res=420 views=-60:20,-100:40,-140:30,0:60 cull=1 follow=B_R_UpperArm across=1 &
./py strip.py clips review/inputs/c.png Hit n=1 frames=12-12 size=.45 res=420 views=-60:0,-100:0,-150:0,-20:-20 cull=1 follow=B_R_UpperArm across=1 & 
./py strip.py clips review/inputs/d.png Dead n=1 frames=0-0 size=.45 res=420 views=-60:20,-100:40,60:40,120:40 cull=1 follow=B_Spine1 across=1 & wait
python3 scripts/_stack.py
