#!/usr/bin/env bash
# stop_b.sh: textured pictures of STOP B (review/stop_b/): turnaround of all tiers, hands, attack strip, death, path, weak texels, sheet of the game shots
P=$(realpath "$(dirname "$0")/.."); C=$P/../claude_shared; V=$C/gltf_venv/bin/python; O=$P/review/stop_b; mkdir -p $O; export TMPDIR=$P/work/tmp
i=0; for s in m422 m422_head; do python3 -B $C/tier_textures.py $P/work/maps/${s}_basecolor.png $P/work/maps/${s}_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_$s $i | tail -1; i=$((i+1)); done; $V $P/scripts/weak.py
r() { local o=$1; shift; timeout 900 $P/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/view.py -- $P/work/lod0.glb $O/$o "$@" > $P/work/logs/view_$o.log 2>&1; grep "^VIEW" $P/work/logs/view_$o.log || tail -4 $P/work/logs/view_$o.log; }
A=0,0,.88:1.95
r turnaround.png bac Standing:0:0:4:$A Standing:0:35:4:$A Standing:0:90:4:$A Standing:0:180:4:$A &
r heads.png bac Standing:0:0:2:0,-.05,1.55:.42 Standing:0:40:2:0,-.05,1.55:.42 Standing:0:90:2:0,-.03,1.55:.42 Standing:0:180:2:0,0,1.55:.42 &
r hands.png b Standing:0:0:0:.33,-.08,.86:.36 Standing:0:90:0:.33,-.1,.86:.36 Standing:0:0:0:-.33,-.08,.86:.36 Standing:0:-90:0:-.33,-.1,.86:.36 Attack:22:20:5:0,-.7,.5:.9 &
r attack_strip.png b Attack:0:55:6:0,-.35,.95:2.5 Attack:7:55:6:0,-.35,.95:2.5 Attack:12:55:6:0,-.35,.95:2.5 Attack:17:55:6:0,-.35,.95:2.5 Attack:20:55:6:0,-.35,.95:2.5 Attack:22:55:6:0,-.35,.95:2.5 Attack:27:55:6:0,-.35,.95:2.5 Attack:36:55:6:0,-.35,.95:2.5 & 
r weak.png w Standing:0:0:4:$A Standing:0:90:4:$A Standing:0:180:4:$A Standing:0:-90:4:$A &
wait; $V $P/scripts/traj.py $O/attack_path.png Attack:.72 | tail -3
