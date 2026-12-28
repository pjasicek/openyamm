#!/usr/bin/env bash
# All gates on export/ into review/claude/stopC2/, the slow ones in parts side by side. Run after rebuild.sh.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra; S=$P/scripts; G=$P/export/mm6_mer1.glb; O=$P/review/claude/stopC2; H=$P/../opus_wave/leadf_heavy.sh; T=$P/work/tmp
python3 $S/check_glb.py $G $P/export/mm6_mer1_club_astra.glb > $O/check_glb.txt 2>&1 &
python3 $S/energy.py $G > $O/energy.txt 2>&1 &
python3 $S/scan.py $G > $O/scan.txt 2>&1 &
python3 $S/cloth_motion.py $G > $O/cloth_motion.txt 2>&1 &
python3 $S/robe_wobble.py $G Attack Walk2 Jog Hit Fidget > $O/robe.txt 2>&1 &
python3 $S/arm_spin.py $G > $O/arm_spin.txt 2>&1 &
wait
for r in Standing Walk2 Jog Fidget Attack Hit Death Dead; do (python3 $S/touch.py $r > $T/t2_$r.txt 2>&1) & done; wait
cat $T/t2_Standing.txt $T/t2_Walk2.txt $T/t2_Jog.txt $T/t2_Fidget.txt $T/t2_Attack.txt $T/t2_Hit.txt $T/t2_Death.txt $T/t2_Dead.txt > $O/touch.txt
for k in floor ends grasp; do python3 $S/$k.py > $O/$k.txt 2>&1 & done; python3 $S/gapb.py > $O/belt_gap.txt 2>&1 & python3 $S/legs.py > $O/legs.txt 2>&1 & python3 $S/under.py > $O/under.txt 2>&1 & python3 $S/turned.py > $O/turned.txt 2>&1 &
python3 $S/thickness.py > /dev/null 2>&1 &
python3 $P/../opus_wave/motion_trace/toe_drag.py $G Walk2:1.35 Jog:1.65 > $O/toe_drag.txt 2>&1 &
wait
bash $S/gaits_claude.sh > $O/gaits.txt 2>&1
# see_through in four parts side by side, every clip looked at as before; the lines are put together again
$H mm6_mer1 8 bash $S/st4.sh $G $T > $T/st.log 2>&1
for i in 1 2 3 4; do grep SEE $T/st_$i.txt; done > $O/see_through.txt
echo gates done
