#!/bin/bash
# Lane L1, 2026-12-11: before/after sheets of the coordinator's fix queue, one per family, in
# rise_of_baa/work_l1/fix/before_after/ (the "before" files are the backups each fix script keeps in raw/).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
O=$C/rise_of_baa/work_l1/fix/before_after
mkdir -p $O
BA="python3 $S/l1_before_after.py"
W=$C/rob_water_spirit_claude/references_hd
$BA $O/water_spirit.png --max-h 600 \
  "A 04 arm moved onto the base arm|$W/raw/preconform_orig/04_right.png|$W/04_right.png|960,180,1300,700" \
  "B 03 arm|$W/tier_b/raw/preconform_orig/03_left.png|$W/tier_b/03_left.png|180,180,520,700" \
  "C 04 arm and tail underside|$W/tier_c/raw/preconform_orig/04_right.png|$W/tier_c/04_right.png|300,180,1300,980" \
  "C 02 back, tail back, fluke edge-on|$W/tier_c/raw/precomposite/02_back.png|$W/tier_c/02_back.png|480,150,1060,1024" \
  "B 02 fluke edge-on|$W/tier_b/raw/pre_fluke/02_back.png|$W/tier_b/02_back.png|560,650,980,1024" \
  "B 01 right hip fin|$W/tier_b/raw/pre_fin/01_front.png|$W/tier_b/01_front.png|600,420,950,620" \
  "B 01 haze cleared|$W/tier_b/raw/pre_haze/01_front.png|$W/tier_b/01_front.png|500,0,1040,300"
R=$C/rob_wolf_raider_claude/references_hd
$BA $O/wolf_raider.png "03 arms (near hand on the saddle horn)|$R/raw/precomposite/03_left.png|$R/03_left.png|520,0,1000,600"
R=$C/rob_swordsman_claude/references_hd/tier_b
$BA $O/swordsman_b.png "02 tabard halves swapped|$R/raw/pre_swap/02_back.png|$R/02_back.png|300,250,724,1000" \
  "03 griffin removed|$R/raw/precomposite/03_left.png|$R/03_left.png|250,250,800,1000"
R=$C/rob_crossbowman_claude/references_hd
$BA $O/crossbowman_a.png "01 face|$R/raw/pre_skin/01_front.png|$R/01_front.png|330,60,700,400" \
  "03 face|$R/raw/pre_skin/03_left.png|$R/03_left.png|330,60,700,400" \
  "00 face|$R/raw/pre_skin/00_three_quarter.png|$R/00_three_quarter.png|330,60,700,400" \
  "04 face|$R/raw/pre_skin/04_right.png|$R/04_right.png|330,60,700,400"
R=$C/rob_brute_goblin_claude/references_hd
$BA $O/brute_goblin.png --max-h 600 \
  "B 00 helmet, goatee|$R/tier_b/raw/precomposite/00_three_quarter.png|$R/tier_b/00_three_quarter.png|300,30,650,350" \
  "B 01 helmet, boots|$R/tier_b/raw/precomposite/01_front.png|$R/tier_b/01_front.png|150,0,874,1536" \
  "B 02 boots, X straps|$R/tier_b/raw/precomposite/02_back.png|$R/tier_b/02_back.png|150,0,874,1536" \
  "B 03 bronze pauldron|$R/tier_b/raw/precomposite/03_left.png|$R/tier_b/03_left.png|330,240,700,720" \
  "A 01 skin smoothed|$R/raw/pre_skin_smooth/01_front.png|$R/01_front.png|300,200,724,600" \
  "B 02 skin smoothed|$R/tier_b/raw/pre_skin_smooth/02_back.png|$R/tier_b/02_back.png|300,200,724,600"
R=$C/rob_plate_woman_claude/references_hd
$BA $O/plate_woman.png \
  "B 00 eagle crest|$R/tier_b/raw/precomposite/00_three_quarter.png|$R/tier_b/00_three_quarter.png|300,0,724,260" \
  "B 01 eagle crest|$R/tier_b/raw/precomposite/01_front.png|$R/tier_b/01_front.png|300,0,724,260" \
  "B 03 eagle crest|$R/tier_b/raw/precomposite_source/03_left.png|$R/tier_b/03_left.png|300,0,724,260" \
  "B 04 eagle crest|$R/tier_b/raw/precomposite_source/04_right.png|$R/tier_b/04_right.png|300,0,724,260" \
  "C 02 bands under the arms|$R/tier_c/raw/preconform/02_back.png|$R/tier_c/02_back.png|150,250,874,900"
R=$C/rob_recruit_claude/references_hd
$BA $O/recruit.png \
  "A 03 hilt removed|$R/raw/precomposite/03_left.png|$R/03_left.png|330,0,730,420" \
  "B 00 neck wrap|$R/tier_b/raw/preregion/00_three_quarter.png|$R/tier_b/00_three_quarter.png|300,30,730,420" \
  "B 01 neck wrap|$R/tier_b/raw/preregion/01_front.png|$R/tier_b/01_front.png|300,30,730,420" \
  "C 01 neck wrap, spike|$R/tier_c/raw/preregion/01_front.png|$R/tier_c/01_front.png|300,0,730,420" \
  "C 03 neck flap|$R/tier_c/raw/precomposite/03_left.png|$R/tier_c/03_left.png|330,0,730,420" \
  "C 04 neck flap|$R/tier_c/raw/precomposite/04_right.png|$R/tier_c/04_right.png|330,0,730,420"
R=$C/rob_prophet_claude/references_hd
$BA $O/prophet.png "04 halo behind the skull|$R/raw/preregion/04_right.png|$R/04_right.png|420,40,680,360" "04 face, collar, mantle onto the base profile|$R/raw/pre_stretch/04_right.png|$R/04_right.png|380,80,760,480" \
  "03 halo behind the skull|$R/raw/preregion/03_left.png|$R/03_left.png|420,40,680,360"
R=$C/rob_troll_claude/references_hd/tier_c
$BA $O/troll_c.png "01 haze cleared (on grey)|$R/raw/pre_haze/01_front.png|$R/01_front.png|0,0,1024,700"
R=$C/rob_druid_claude/references_hd
$BA $O/druid.png --max-h 500 \
  "A 01 pouch|$R/raw/preregion/01_front.png|$R/01_front.png|300,560,724,800" \
  "A 04 pouch|$R/raw/preregion/04_right.png|$R/04_right.png|380,560,640,800" \
  "B 01 pouch|$R/tier_b/raw/preregion/01_front.png|$R/tier_b/01_front.png|300,560,724,800" \
  "B 03 halo|$R/tier_b/raw/pre_halo/03_left.png|$R/tier_b/03_left.png|250,0,800,700" \
  "C 01 shorts|$R/tier_c/raw/precomposite/01_front.png|$R/tier_c/01_front.png|200,0,824,1100" \
  "C 03 shorts|$R/tier_c/raw/precomposite/03_left.png|$R/tier_c/03_left.png|250,0,800,1100"
R=$C/rob_corrupted_elf_claude/references_hd
$BA $O/corrupted_elf.png --max-h 500 \
  "A 01 horns as hair|$R/raw/preconform/01_front.png|$R/01_front.png|350,0,680,260" \
  "A 02 hair lowered, horns as hair|$R/raw/preconform/02_back.png|$R/02_back.png|350,0,680,260" \
  "B 00 medallion hood|$R/tier_b/raw/precomposite/00_three_quarter.png|$R/tier_b/00_three_quarter.png|300,0,700,400" \
  "B 02 medallion hood|$R/tier_b/raw/precomposite/02_back.png|$R/tier_b/02_back.png|330,0,700,500" \
  "B 03 spike tip|$R/tier_b/raw/preregion/03_left.png|$R/tier_b/03_left.png|400,0,640,200" \
  "C 01 spike|$R/tier_c/raw/preregion/01_front.png|$R/tier_c/01_front.png|400,0,640,200" \
  "C 04 dark gaps filled|$R/tier_c/raw/pre_dark_fill/04_right.png|$R/tier_c/04_right.png|540,150,690,300"
R=$C/rob_outlaw_claude/references_hd
$BA $O/outlaw.png --max-h 700 \
  "A 04 cloak closed|$R/raw/precomposite/04_right.png|$R/04_right.png|250,100,800,1500" \
  "B 04 cloak closed|$R/tier_b/raw/precomposite/04_right.png|$R/tier_b/04_right.png|250,100,800,1500" \
  "C 04 cloak closed|$R/tier_c/raw/precomposite/04_right.png|$R/tier_c/04_right.png|250,100,800,1500" \
  "C 02 gloves|$R/tier_c/raw/precomposite/02_back.png|$R/tier_c/02_back.png|100,400,924,900"
R=$C/rob_gorgon_claude/references_hd/tier_c
$BA $O/gorgon_c.png "02 tail back as back scales|$R/raw/precomposite/02_back.png|$R/02_back.png|560,380,960,880"
R=$C/rob_dwarf_claude/references_hd/tier_c
$BA $O/dwarf_c.png "01 seam|$R/raw/preregion/01_front.png|$R/01_front.png|360,270,700,420" \
  "02 seam|$R/raw/preregion/02_back.png|$R/02_back.png|360,270,700,420" \
  "03 seam|$R/raw/preregion/03_left.png|$R/03_left.png|420,240,720,400" \
  "04 seam|$R/raw/preregion/04_right.png|$R/04_right.png|300,240,600,400"
ls $O
