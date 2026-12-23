P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; export TMPDIR=$P/work/tmp
$P/../claude_shared/meshlab_venv/bin/python -W ignore $P/scripts/low.py > $P/work/logs/low.log 2>&1; tail -n 2 $P/work/logs/low.log; python3 $P/scripts/rig.py; bash $P/scripts/run_clips.sh | tail -n 12
$P/../claude_shared/gltf_venv/bin/python $P/scripts/export.py | tail -n 1; python3 $P/../opus_wave/check_glb.py $P/work/clay.glb
bash $P/scripts/see.sh $P/work/clay.glb g2 | cut -c1-260 &
python3 $P/scripts/gait.py --candidate $P/work/clay.glb --set walking=Walking --set run=Running 2>&1 | tail -n 6
S="python3 $P/scripts/strip.py"; r() { o=$1; shift; $S $P/review/$o "$@" cols=8 res=320; }
one() { c=$1; v=$2; shift 2; for t in "$@"; do echo $c:$t:$v:0,-.1,1.05:2.5; done; }
r A_attack.png $(one Attack 0/5 0 .1 .2 .35 .467 .533 .567 .6 .633 .667 .7 .767 .867 1.0 1.2 1.4) $(one Attack 90/5 0 .1 .2 .35 .467 .533 .567 .6 .633 .667 .7 .767 .867 1.0 1.2 1.4)
r A_cast.png $(one Cast 35/5 0 .15 .3 .433 .5 .533 .567 .6 .633 .667 .7 .767 .867 1.0 1.2 1.4) $(one Cast 90/5 0 .15 .3 .433 .5 .533 .567 .6 .633 .667 .7 .767 .867 1.0 1.2 1.4)
r A_death.png $(for t in 0 .2 .4 .5 .6 .7 .8 .9 1.0 1.1 1.2 1.3 1.4 1.5 1.567 1.6; do echo Death:$t:60/12:0,0,.8:2.6; done) $(for t in 0 .067 .1 .133 .167 .2 .3 .4 .5 .7 .9; do echo Hit:$t:35/5:0,0,1.0:2.3; done) $(for t in 0 .15 .3 .45 .6; do echo Running:$t:60/5:0,0,1.0:2.3; done)
python3 $P/scripts/trace.py $P/review/A_trace.png Attack:.633 Cast:.633
python3 $P/scripts/hands.py Cast A_hands_Cast.png .4 .5 .567 .6 .633 .667 .7 .8
wait; echo CHECKDONE
