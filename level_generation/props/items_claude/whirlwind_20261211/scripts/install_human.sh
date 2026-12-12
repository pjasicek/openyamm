#!/bin/sh
# Installs the Whirlwind spins on the engine's arms without a full rebake (README.md "Install"): bakes them onto the
# human arms the engine has now (reference/oblivion_poc/glb/arms_hd_human.glb, the pole set's output) into work/, then
# appends the blaster clips and installs with tools/install_model.py --view-model (source in assets_source/engine/view_model,
# the cooked copy into assets_dev/engine/view_model/) and its text keys beside the cooked copy as a new file (the old
# one is hard-linked to the reference copy's keys, which stay as they are). crossbow_set_20261114/scripts/rebake_arms.sh
# does the same for every race from the pristine arms.
cd "$(dirname "$0")/../../../../.." || exit 1
W=level_generation/props/items_claude/whirlwind_20261211
G=reference/oblivion_poc/glb
K=assets_dev/engine/view_model/arms.textkeys.json
mkdir -p $W/work
python3 $W/scripts/bake_whirlwind_clips.py $G/arms_hd_human.glb $G/arms_hd_human.textkeys.json \
  $W/work/arms_hd_human.glb $W/work/arms_hd_human.textkeys.json || { echo "bake failed"; exit 1; }
B=level_generation/props/items_claude/blasters_20261212
mkdir -p $B/work
python3 $B/bake.py $W/work/arms_hd_human.glb $W/work/arms_hd_human.textkeys.json \
  $B/work/arms.glb $B/work/arms.textkeys.json || { echo "blaster bake failed"; exit 1; }
python3 level_generation/solo_action_arms_20261113/scripts/apply_arm_skins.py \
  $B/work/arms.glb $B/work/arms_skinned.glb || exit 1
tools/heavy.sh 8 python3 tools/install_model.py $B/work/arms_skinned.glb --view-model --name arms.glb \
  || { echo "install failed"; exit 1; }
cp $B/work/arms.textkeys.json $K.whirlwind.tmp && chmod 644 $K.whirlwind.tmp && mv -f $K.whirlwind.tmp $K \
  || { echo "text keys not installed"; exit 1; }
echo "installed: $(grep -c whirlwind $K) whirlwind clips in $K"
