#!/bin/bash
# STOP A2 rulers: native bitmap beside the model, plates, skirt and boots
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/claude; O=${1:-/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/tmp}; T=${2:-r2}
python3 $S/ruler.py $O/${T}_plate_front.png 0 820 1200 0 0 860
python3 $S/ruler.py $O/${T}_plate_quarter.png 1 820 1200 0 0 860
python3 $S/ruler.py $O/${T}_plate_side.png 2 820 1200 0 0 600
python3 $S/ruler.py $O/${T}_skirt_front.png 0 0 660 0 0 860
python3 $S/ruler.py $O/${T}_skirt_quarter.png 1 0 660 0 0 860
