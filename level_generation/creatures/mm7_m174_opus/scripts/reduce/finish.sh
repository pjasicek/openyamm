#!/usr/bin/env bash
# finish.sh <in.glb> <out.glb>: last step of every build: the old clip names as second names (Walking = Walk2, Running = Jog), because the game refuses a mod's row that names a missing clip
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; T=$C/mm7_m174_opus/work/reduce/alias.glb; set -e
python3 -B $C/claude_shared/add_clip_alias.py "$1" $T Walking Walk2; python3 -B $C/claude_shared/add_clip_alias.py $T "$2.new" Running Jog; mv "$2.new" "$2"; sha256sum "$2"
