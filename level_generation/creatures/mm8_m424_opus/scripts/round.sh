# one round: game mesh (unless NOLOW), rig, clips, gates, blade numbers, strips
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; S=$P/scripts; R=$P/review; V=$P/../claude_shared/gltf_venv/bin/python; A=()
[[ -n "${NOLOW:-}" ]] || A+=(low.py rig_mesh.py)
[[ -n "${NOCLIPS:-}" ]] || A+=("sh:$V -W ignore $S/clips.py" "sh:$V -W ignore $S/rest.py" "sh:$V -W ignore $S/calm.py")
A+=("sh:$V $S/look.py")
N=12 bash $S/steps.sh "${A[@]}" || exit 1
N=60 bash $S/steps.sh "see_npz.py | strip.py $R/st_attack.png Attack:front:14 Attack:left:14 + $R/st_blow.png Attack:front,left:5:17-22 + $R/st_attack_hand.png Attack:front@R:12 Attack:right@R:12 Attack:front@L:12 Attack:left@L:12 zoom=.62,.62,1.1 + $R/traj_attack.png traj=Attack:.667 zoom=2.15,3.0,.95 | strip.py $R/st_stand.png Standing:front,left,back,tq:1 zoom=1.9,1.6,.92 + $R/st_native.png Standing:front,q1,right,q3,back:1 zoom=1.9,1.5,.92 + $R/st_hands.png Standing:front@R,right@R,back@R,left@R,front@L,left@L,back@L:1 Fidget:front@R,right@R,back@R,left@R:1:28-28 zoom=.27,.27,.95 + $R/st_fidget.png Fidget:front:12 Fidget:left:12 zoom=2.4,1.6,1.05 + $R/st_gait.png Walking:left:10 Running:left:10 Hit:left:10 Death:left:10 + $R/st_back.png Walking:back:8 Running:back:8 Attack:back:8 Hit:back:8 Death:back:8 | $(bash $S/look_hair.sh low)" "sh:$V $S/blade_nums.py Standing Walking Running Attack Hit Fidget" | grep -- "->\|SEE\|peak\|Error" | cut -c1-200
IN_SLOT=1 bash $S/gates.sh | cut -c1-260
