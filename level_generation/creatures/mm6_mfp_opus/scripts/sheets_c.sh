#!/usr/bin/env bash
# sheets_b.sh <run>: the in-game pictures of game_b.sh as sheets in review/stopC
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; n=$1; I=$P/review/ingame; S="$P/py gsheet.py"; b=0,230,1600,900
l() { ls $I/$1 | grep "^$2.*png" | sed "s#^#$1/#" | head -$3; }
$S stopC/game_close.png 1 1600 900 - $n/01-close.png old/01-close.png; $S stopC/game_near.png 1 1600 900 - $n/02-near.png old/02-near.png; $S stopC/game_mid.png 1 1600 900 - $n/03-mid.png old/03-mid.png
$S stopC/game_faces.png 3 800 750 400,150,1200,900 $(l ${n}_face 0 3); $S stopC/game_look.png 2 1200 675 - $(l ${n}_look look 4)
$S stopC/game_attack.png 4 640 360 160,180,1440,900 $(l ${n}_attack clip 16); $S stopC/game_fight.png 4 800 450 - $(l ${n}_fight approach 12) $(l ${n}_fight death 4)
$S stopC/game_death.png 4 640 480 400,200,1200,800 $(l ${n}_death clip 20); $S stopC/game_corpse.png 2 1200 675 - ${n}_corpse/01-front.png ${n}_corpse/02-behind.png old_corpse/01-front.png old_corpse/02-behind.png
$S stopC/game_lods.png 1 1600 670 $b $n/01-close.png ${n}_lod1/01-close.png ${n}_lod2/01-close.png ${n}_lod3/01-close.png; $S stopC/game_lods_near.png 2 1200 510 400,300,1200,640 $n/02-near.png ${n}_lod1/02-near.png ${n}_lod2/02-near.png ${n}_lod3/02-near.png
$S stopC/game_back_m406.png 1 1600 670 $b ${n}_back/01-close.png m406/01-close.png
