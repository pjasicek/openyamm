#!/bin/bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; L="python3 $P/scripts/claude/look.py $P/work/tmp"
$L/o_hit.png Hit 0,.06,.12,.18,.24,.3,.4,.5,.58 0,-90 0 1700 0,60,700 300 &
$L/o_fid.png Fidget 0,.3,.6,.9,1.2,1.5,1.8,2.1,2.4 0,-90 0 1700 0,60,700 300 &
$L/o_death.png Death .1,.25,.4,.52,.64,.76,.9,1.1,1.5 -90,-30 10 2300 0,-250,550 300 &
$L/o_walk.png Walk2 0,.095,.19,.285,.38,.475,.57,.665,.75 0,-90 0 1700 0,60,700 300 &
$L/o_run.png Running 0,.09,.18,.27,.36,.45,.54,.63,.72 0,-90 0 1700 0,60,700 300 &
wait
