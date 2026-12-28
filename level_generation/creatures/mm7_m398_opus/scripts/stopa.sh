#!/bin/bash
# stopa.sh <1|2|3|4>: pictures for STOP A into work/film/sa_*.png (put together by stopa.py)
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus/scripts; F=work/film
body() { for a in 0 315 270 225 180; do printf "Standing:0:$a:0:0,0,.86:1.9;"; done | sed 's/;$//'; }
case $1 in
1) bash $S/clay.sh $F/sa_hi.png s_skull,s_helmet,s_cuirass,s_trunk,s_cloth,s_arm,s_hand,s_leg,s_boot which=high view=0:0,315:0,270:0,225:0,180:0 cols=5 at=0,0,.9 size=1.95 res=620 asp=.85
   bash $S/bl.sh stills.py $F/sa_lo.png "cells=$(body)" res=620 asp=.85 -- stills.py $F/sa_old.png "cells=$(body)" res=620 asp=.85 model=old | grep PICTURE ;;
2) H="Standing:0:0:0:B_Head+0,0,.05:.42:1.0;Standing:0:315:0:B_Head+0,0,.05:.42:1.0;Standing:0:270:0:B_Head+0,0,.05:.42:1.0;Standing:0:90:0:B_Head+0,0,.05:.42:1.0;Standing:0:180:0:B_Head+0,0,.05:.42:1.0;Standing:0:0:60:B_Head+0,0,.05:.42:1.0"
   bash $S/bl.sh stills.py $F/sa_head.png "cells=$H" res=640 cols=3 -- stills.py $F/sa_head_old.png "cells=${H//B_Head+0,0,.05/0,-.06,1.49}" res=640 cols=3 model=old | grep PICTURE ;;
3) bash $S/bl.sh stills.py $F/sa_grip.png "cells=Standing:0:0:0:B_R_Hand+0,0,-.04:.42;Standing:0:90:0:B_R_Hand+0,0,-.04:.42;Standing:0:180:0:B_R_Hand+0,0,-.04:.42;Standing:0:270:0:B_R_Hand+0,0,-.04:.42;Standing:0:0:0:B_L_Hand+0,0,-.04:.42;Standing:0:90:0:B_L_Hand+0,0,-.04:.42;Standing:0:180:0:B_L_Hand+0,0,-.04:.42;Standing:0:270:0:B_L_Hand+0,0,-.04:.42" cols=4 res=480 -- stills.py $F/sa_feet.png "cells=Standing:0:0:10:B_L_Foot+0,-.04,.10:.55;Standing:0:90:10:B_L_Foot+0,-.04,.10:.55;Standing:0:0:10:B_R_Foot+0,-.04,.10:.55;Standing:0:270:10:B_R_Foot+0,-.04,.10:.55;Standing:0:0:10:B_L_Forearm:.42;Standing:0:90:10:B_L_Forearm:.42;Standing:0:270:10:B_R_Calf:.42;Standing:0:0:10:B_L_Calf:.42" cols=4 res=480 | grep PICTURE ;;
4) V=$(for f in 0 6 10 13 15 17 18 19 20 21 22 23 24 25 27 32; do printf "Attack:$f:0:4:0,-.2,1.25:2.0:2.4;"; done | sed 's/;$//'); O=$(for f in 0 3 6 8 10 12 14 16 18 20 22 24 26 28 30 32; do printf "Attack:$f:0:4:0,-.2,1.25:2.0:2.4;"; done | sed 's/;$//')
   bash $S/bl.sh stills.py $F/sa_blow.png "cells=$V" cols=8 res=420 -- stills.py $F/sa_blow_old.png "cells=$O" cols=8 res=420 model=old | grep PICTURE ;;
esac
