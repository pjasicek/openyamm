#!/bin/bash
# The whole shape again with the present clips: points, staff cup, skirt, solved weights of the mail, lining, paint of the jaw branch. Log work/logs/shape_round.txt, ends "SHAPE fin".
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; export OMP_NUM_THREADS=4
{ for s in "shape_panel2.py" "staff_cup.py" "skirt_shape.py" "blade_weights.py skirt" "lining_in.py" "paint_panel2.py"; do echo "== $s"; python3 -W ignore -B $P/scripts/$s || echo "BROKEN $s"; done; echo "SHAPE fin"; } > $P/work/logs/shape_round.txt 2>&1
