#!/usr/bin/env bash
# The plate woman's cook sidecars: staged by stage_sidecars_pw.py, then rob_normal_sidecars_install.sh's loop puts
# them beside the sources and cooks each model for desktop under the install lock.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
I=$P/work/install
python3 $P/scripts/stage_sidecars_pw.py $I/stage
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/rob_normal_sidecars_install.sh $I/stage 'rob_plate_woman*'
ls -la /home/pjasicek/github/OpenYAMM/assets_source/engine/models/ | grep "plate_woman.*cook"
