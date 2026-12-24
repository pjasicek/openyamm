#!/usr/bin/env bash
# All single poses of the torn costume in the game (purple tier) -> review/ingame/<run>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/outfit_pose.py $1 cast=Cast:0.62:30:8:200:.95 cast2=Cast:0.35:-20:8:200:1.05 walk=Walking:0.25:35:8:200:.85 walk2=Walking:0.6:70:8:200:.85 death=Death:0.8:20:12:230:.5 deathfeet=Death:1.1:0:8:210:0:-.1:.35 \
  dead=Dead:0:80:32:240:0:-.1:.1 deadfront=Dead:0:-40:32:240:0:-.1:.1 deadfeet=Dead:0:0:16:220:0:-.1:.1 deadfeetlow=Dead:0:0:5:190:0:-.1:.15 legs=Standing:0:10:0:95:.62 legsside=Standing:0:-75:0:105:.62 legsback=Standing:0:180:-10:115:.62 legslow=Standing:0:8:-40:120:.7 \
  armr=Standing:0:-60:5:95:-.24:0:1.16 armrin=Standing:0:25:5:95:-.24:0:1.16 armrback=Standing:0:-110:5:100:-.2:0:1.25 arml=Standing:0:60:5:95:.24:0:1.16 castarms=Cast:0.35:0:5:115:1.35 head=Standing:0:15:3:50:1.58
