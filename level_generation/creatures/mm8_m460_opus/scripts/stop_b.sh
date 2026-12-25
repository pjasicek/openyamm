#!/usr/bin/env bash
# stop_b.sh: textured pictures from the final GLB for STOP B -> review/B_*.png (tview.py: one row per tier). The figure is 1.8 m high in its own metres, the staff reaches 1.9 m.
P=$(dirname "$(dirname "$(realpath "$0")")"); G=$P/export/mm8_m460.glb; R=$P/review; V="bash $P/scripts/tv.sh"; H=0,-.05,1.64:.50
$V 900 $G $R/B_turnaround.png abc Standing:20:0:3:-.10,-.05,.96:2.10 Standing:20:-45:3:-.10,-.05,.96:2.10 Standing:20:-90:3:-.10,-.05,.96:2.10 Standing:20:180:3:-.10,-.05,.96:2.10 Standing:20:90:3:-.10,-.05,.96:2.10
$V 1000 $G $R/B_faces.png abc Standing:20:0:2:$H Standing:20:-45:2:$H Standing:20:90:2:$H Standing:20:0:20:$H Standing:20:180:8:$H
$V 800 $G $R/B_grip.png a Standing:0:0:5:-.50,-.42,1.22:.30 Standing:0:40:5:-.50,-.42,1.22:.30 Standing:0:90:5:-.50,-.42,1.22:.30 Strike:17:0:5:-.14,-.50,1.24:.36 Strike:17:-60:5:-.14,-.50,1.24:.36 Cast:43:0:5:-.24,-.52,1.33:.40
$V 560 $G $R/B_victim.png a $(for f in 13 15 17 19; do echo Strike:$f:0:3:0,-.2,1.0:2.2; done; for f in 24 34 39 43; do echo Cast:$f:0:3:0,-.2,1.0:2.2; done)
$V 560 $G $R/B_other.png a Walking:0:-60:5:0,-.1,.95:2.2 Walking:8:-60:5:0,-.1,.95:2.2 Jog:4:-60:5:0,-.1,.95:2.2 Hit:6:-25:5:0,-.1,.95:2.2 Fidget:30:-25:5:0,-.1,.95:2.2 Death:20:-40:12:0,-.1,.75:2.5 Death:44:-140:12:0,-.1,.50:2.5 Dead:0:-40:30:0,-.1,.20:2.6 Dead:0:180:12:0,-.1,.20:2.6
ls -la $R/B_*.png
