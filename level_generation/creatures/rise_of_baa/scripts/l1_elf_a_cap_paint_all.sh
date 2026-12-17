#!/bin/bash
# Lane L1, 2026-12-11 (elf A cap repaint): runs l1_elf_a_cap_paint.py on all five views into
# rise_of_baa/work_l1/elf_a_cap/out/ (debug images beside them) and a contact sheet. Does not touch references_hd.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rise_of_baa/work_l1/elf_a_cap/out
mkdir -p $W
run() {
    local v=$1; shift
    python3 $S/l1_elf_a_cap_paint.py --view $v --out $W/$v.png --debug $W/dbg_$v.png "$@"
}
run 01_front --anchor "400,380,905,1000" --pairs "380,412>302,364;966,352>1036,366" \
    --ear-boxes "285,345,372,560;960,345,1050,560"
run 00_three_quarter --anchor "270,330,655,960" \
    --pairs "680,600>712,600;700,600>762,600;681,700>723,700;710,700>776,700;806,700>827,700;684,800>732,800;712,800>786,800;816,800>883,800;692,900>735,900;725,900>789,900"
run 03_left --anchor "120,330,640,920" --mthr 95 --bcut 860
run 04_right --anchor "614,330,1134,920" --bcut 860
run 02_back --anchor "500,360,760,840" --ear-boxes "205,340,345,560;830,340,965,560"
python3 $S/l1_crop.py $W/sheet_out.png 0 0 1254 1254 0.4 $W/01_front.png $W/00_three_quarter.png $W/03_left.png \
    $W/02_back.png $W/04_right.png
python3 $S/l1_crop.py $W/sheet_dbg.png 0 0 1254 1254 0.4 $W/dbg_01_front.png $W/dbg_00_three_quarter.png \
    $W/dbg_03_left.png $W/dbg_02_back.png $W/dbg_04_right.png
