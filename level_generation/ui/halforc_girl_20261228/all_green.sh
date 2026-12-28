# the six candidates: work/face/f*.png -> work/face/o1..o6.png
g() { python green.py work/face/$1.png work/face/$2.png $3 $4 $5 $6 & }
g f1 o1 middle amber 348,415
g f2 o2 middle amber 354,415
g f3 o3 npc0604 green 356,418
g f5 o4 npc0604 amber 354,418
g f4 o5 middle amber 343,421
g f2 o6 middle amber 354,415 --orc
wait
