#!/usr/bin/env bash
# The gates that take a GLB, on the painted pair in ready/ (into review/claude/stopE/final_*.txt). The others read export/; same.py proves that both are the same mesh and clips.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra; S=$P/scripts; G=$P/ready/mm6_mer1.glb; O=$P/review/claude/stopE; T=$P/work/tmp
python3 $S/check_glb.py $G $P/ready/mm6_mer1_club_astra.glb > $O/final_check_glb.txt 2>&1 &
python3 $S/energy.py $G > $O/final_energy.txt 2>&1 &
python3 $S/scan.py $G > $O/final_scan.txt 2>&1 &
python3 $S/cloth_motion.py $G > $O/final_cloth_motion.txt 2>&1 &
python3 $S/robe_wobble.py $G Attack Walk2 Jog Hit Fidget > $O/final_robe.txt 2>&1 &
python3 $S/arm_spin.py $G > $O/final_arm_spin.txt 2>&1 &
python3 $P/../opus_wave/motion_trace/toe_drag.py $G Walk2:1.35 Jog:1.65 > $O/final_toe_drag.txt 2>&1 &
wait
bash $P/../opus_wave/leadf_heavy.sh mm6_mer1 8 bash $S/st4.sh $G $T > $T/st.log 2>&1
for i in 1 2 3 4; do grep SEE $T/st_$i.txt; done > $O/final_see_through.txt
echo final gates done
