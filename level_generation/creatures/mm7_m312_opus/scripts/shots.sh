cd "$(dirname "$0")"; S=../review/inputs
python3 strip.py Standing $S/q_neck.png -35/8 3 .75 1.25 0 20 & python3 strip.py Death $S/q_death.png 90/5 7 2.1 .7 6 12 18 24 30 36 41 & python3 strip.py Death $S/q_death2.png -30/50 5 2.1 .3 12 18 24 30 41 & python3 strip.py Running $S/q_run.png -150/10 7 & python3 strip.py Walking $S/q_walk.png 0/5 7 & wait
