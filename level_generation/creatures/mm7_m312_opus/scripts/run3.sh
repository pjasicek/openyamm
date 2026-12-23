# run3.sh [clips]: clips, attack pictures, gate
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; S=../review/inputs
[[ -n "${1:-}" ]] || python3 clips.py Standing || exit 1
python3 clips.py "$@" || exit 1
python3 strip.py Attack $S/a1.png -30/8 6 1.3 1.1 0 5 9 12 15 18 21 24 27 33 38 44 & python3 strip.py Attack $S/a2.png 90/5 6 1.6 1.0 0 5 9 12 15 18 21 24 27 33 38 44 & python3 strip.py Death $S/q_death.png 90/5 7 2.1 .7 6 12 18 24 30 36 41 & python3 strip.py Hit $S/q_walk.png -60/8 7 2.1 .85 3 7 9 15 22 25 28 &
python3 gate.py "$@"; wait
python3 strip.py Fidget2 $S/f2.png -20/8 6 1.4 1.05 0 10 20 30 40 50 & python3 strip.py Fidget3 $S/f3.png 30/8 7 1.4 1.05 0 15 30 50 75 100 107 & python3 strip.py Talk $S/f4.png -20/8 6 1.4 1.05 0 10 20 30 40 50 & python3 strip.py Fidget $S/f1.png -20/8 6 1.4 1.05 0 10 20 30 40 50 & python3 traj.py $S/traj.png & python3 see_clips.py 8 > ../work/see.log 2>&1; wait
python3 handstrip.py $S/hand.png 5 8 10 14 18 24
echo ALLDONE
