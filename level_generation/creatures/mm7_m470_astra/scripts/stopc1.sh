# All pictures and gates of STOP C1 from work/claude/clay.glb.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; S=$P/scripts; K=$P/work/claude; O=$P/review/claude/${STOP:=stopC1}; export STOP PYTHONDONTWRITEBYTECODE=1
bash $K/final1.sh
f() { python3 $S/film.py "$@" > $K/film_$1.txt 2>&1 || { echo FAILED $1; tail -2 $K/film_$1.txt; }; }
f stand Standing 0 0 1 2.0 .88 0 700 0,-90,-45,180 &
f attack Attack 0 42 2 2.0 1.0 0 400 999 &
f attack2 Attack 0 42 2 2.5 1.0 .35 400 -90 &
f walk Walking 0 28 2 2.0 .9 0 400 -90,0 &
f hit Hit 0 15 1 2.0 .95 0 400 -90,0 &
f run_back Running 0 80 8 1.2 1.3 0 300 180,-90 &
wait
f sprint_back Sprint 0 64 8 1.2 1.3 0 300 180,-90 &
f walk_back Walking 0 27 3 1.2 1.3 0 300 180,-90 &
f hit_back Hit 0 14 1 1.3 1.3 0 300 180,-90 &
f fall Death 0 42 3 2.4 .84 -.43 400 -90 &
f corpse_hair Dead 0 0 1 1.0 .15 -.9 700 90,0 &
python3 $S/overlay.py glb > $K/film_overlay.txt 2>&1 || echo FAILED overlay &
python3 $S/attack_native.py > $K/film_native.txt 2>&1 || echo FAILED native &
wait
for k in v1 v3 v4 v5 hands; do python3 $K/$k.py > $K/film_$k.txt 2>&1 || echo FAILED $k & done
python3 $S/fix_pictures4.py after || echo FAILED fix4 &
wait
python3 $K/pairs.py
python3 $K/wrap.py $O/attack.png 7 400; python3 $K/wrap.py $O/attack2.png 6 400
python3 $K/seam.py
