# STOP A round on work/rigged.blend: clips, strips, gates, untextured GLB with its checks, gait gate, report pictures. Run: any.sh env W=200 bash round_a.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; S=$P/scripts; R=$P/review; C=$P/../claude_shared; V=$C/gltf_venv/bin/python; G=$P/export/mm8_m424_plain.glb
NOLOW=${NOLOW:-} bash $S/round.sh
$V $S/extra_gate.py; $V $S/export_plain.py | tail -1; bash $S/glb_checks.sh $G plain
$V $C/postprocess/gait_gate.py --world mm8 --model mm8_m424.glb --candidate $G --set walking=Walking --set run=Running --set scale=110.9 2>&1 | tail -4
N=2 bash $S/steps.sh "$(bash $S/look_hair.sh low) | strip.py $R/st_toss.png Fidget:right@R:10:15-24 Fidget:left@R:10:15-24 Fidget:right@R:10:34-43 Fidget:left@R:10:34-43 zoom=.62,.42,1.0 + $R/st_death.png Death:left:12 Death:back:12 zoom=2.0,2.4,.8 | holes_pic.py $R/worst.png Standing:0:0,-60:.4,.1,0,1.42 Attack:20:0,15:.5,0,-.1,1.4 Death:39:0,15:1.0,0,.4,.2 Running:3:180,-25:.6,0,0,.5"
bash $S/steps.sh "holes_pic.py $R/hair_attack.png Attack:9:180,20:.6,0,-.1,1.42 Attack:14:180,20:.6,0,-.1,1.42 Attack:21:180,20:.6,.08,-.2,1.42 Attack:21:-130,20:.6,0,-.2,1.42 Attack:21:130,20:.6,.05,-.25,1.38 Attack:24:180,20:.6,.08,-.2,1.42 Attack:28:180,20:.6,.08,-.2,1.42 Attack:28:-130,20:.6,0,-.2,1.42 Attack:28:130,20:.6,.05,-.25,1.38 Attack:33:180,20:.6,.05,-.15,1.42 Attack:37:180,20:.6,0,-.1,1.42 Death:13:180,20:.6,0,.1,1.3 Standing:0:-40,15:.5,0,0,1.42 Standing:0:40,15:.5,0,0,1.42 Standing:0:180,15:.5,0,0,1.42 Fidget:28:180,0:.5,0,0,.8"
$V $S/stop_a.py; $V $S/silhouette.py
