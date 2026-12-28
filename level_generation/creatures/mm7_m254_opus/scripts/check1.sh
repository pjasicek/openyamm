#!/usr/bin/env bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; T=$P/work/tmp
s() { "$P/scripts/run.sh" strip.py "$@" 2>&1 | tail -1; }
s $T/wa.png Walk2 in=$T/c_Walk2.npz every=4 views=side,front per=9 h=420 & s $T/sp.png Sprint in=$T/c_Sprint.npz every=2 views=side,front per=10 h=380 &
s $T/de.png Death in=$T/c_Death.npz f=0,4,8,12,16,20,24,26,28,30,32,35,38,50 views=side,q per=7 h=400 room box=-2.3,.8,-.1,1.9 &
s $T/dd.png Dead in=$T/c_Death.npz f=0 views=top,side,front,q per=4 h=700 box=-1.6,1.6,-.9,1.1 &
s $T/zoom.png Attack in=$T/c_Attack.npz f=10,13,16,19,22,24 views=q,front,back per=6 h=560 box=-0.6,0.6,1.0,2.0 & wait
