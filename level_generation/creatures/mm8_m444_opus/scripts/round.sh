# clips, gates and strips: round.sh [clip ...] (NOCLIPS=1: only pictures; NOPIC=1: only numbers)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; S=$P/scripts; R=$P/review; V=$P/../claude_shared/gltf_venv/bin/python
[[ -n "${NOCLIPS:-}" ]] || N=45 bash $S/steps.sh "sh:$V -W ignore $S/clips.py $*" || exit 1
N=60 bash $S/steps.sh "hand_gate.py $*"
[[ -n "${NOPIC:-}" ]] || N=2 bash $S/steps.sh "strip.py $R/st_stand.png Standing:front,tq,right,left,back:1 zoom=1.95,1.5,.92 + $R/st_attack.png Attack:front:12 Attack:right:12 zoom=2.2,1.9,1.05 + $R/st_gait.png Walking:front:10 Walking:right:10 Running:front:10 Running:right:10 | strip.py $R/st_other.png Hit:right:10 Fidget:front:10 Death:right:10 zoom=2.1,1.9,.95 + $R/st_hands.png Standing:front@R,right@R,left@R,front@L,right@L,left@L:1 Attack:front@R,right@R,left@R,front@L,right@L,left@L:1:14-14 zoom=.42,.42,.95 + $R/traj_attack.png traj=Attack:.467 zoom=2.15,2.6,.95"
