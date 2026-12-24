#!/usr/bin/env bash
# stop_b.sh [sheet ...]: textured pictures of STOP B (review/stop_b/), all at the same time: turnaround and faces of all tiers, hands, attack strip, death, idle, texels no view saw, path of the blow
P=$(realpath "$(dirname "$0")/.."); C=$P/../claude_shared; V=$C/gltf_venv/bin/python; O=$P/review/stop_b; mkdir -p $O; export TMPDIR=$P/work/tmp; W=" ${*:-turnaround heads hands attack death idle weak} "
python3 -B $C/tier_textures.py $P/work/maps/m154_basecolor.png $P/work/maps/m154_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m154 0 | tail -1; [[ $W == *" weak "* ]] && $V $P/scripts/weak.py
r() { local o=$1; shift; [[ $W == *" $o "* ]] || return 0; timeout 900 $P/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/view.py -- $P/work/lod0.glb $O/$o.png "$@" > $P/work/logs/view_$o.log 2>&1; grep "^VIEW" $P/work/logs/view_$o.log || tail -4 $P/work/logs/view_$o.log; }
A=0,0,.88:1.95; H=0,-.05,1.52:.50
r turnaround abc Standing:0:0:4:$A Standing:0:35:4:$A Standing:0:90:4:$A Standing:0:180:4:$A &
r heads abc Standing:0:0:2:$H Standing:0:40:2:$H Standing:0:90:2:$H Standing:0:180:2:$H &
r hands a Standing:0:0:0:.30,-.10,.86:.40 Standing:0:90:0:.30,-.1,.86:.40 Standing:0:0:0:-.33,-.12,.88:.40 Standing:0:-90:0:-.33,-.12,.88:.40 Attack:20:20:5:0,-.3,1.35:.8 &
r attack a Attack:0:40:6:0,-.1,1.0:2.2 Attack:6:40:6:0,-.1,1.0:2.2 Attack:11:40:6:0,-.1,1.0:2.2 Attack:16:40:6:0,-.1,1.0:2.2 Attack:20:40:6:0,-.1,1.0:2.2 Attack:23:40:6:0,-.1,1.0:2.2 Attack:27:40:6:0,-.1,1.0:2.2 Attack:36:40:6:0,-.1,1.0:2.2 &
r death a Death:0:60:10:0,.4,.8:2.6 Death:9:60:10:0,.4,.8:2.6 Death:16:60:10:0,.4,.8:2.6 Death:23:60:10:0,.4,.8:2.6 Death:28:60:10:0,.4,.8:2.6 Death:35:60:10:0,.4,.8:2.6 &
r idle a Fidget:20:20:4:$A Fidget:40:20:4:$A Fidget:56:20:4:$A Walking:8:60:4:$A Running:6:60:4:$A Hit:7:60:4:$A &
r weak w Standing:0:0:4:$A Standing:0:90:4:$A Standing:0:180:4:$A Standing:0:-90:4:$A &
wait
