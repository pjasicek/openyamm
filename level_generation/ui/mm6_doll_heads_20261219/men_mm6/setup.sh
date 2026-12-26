#!/bin/bash
# For each MM6 man: the MMerge layers (as installed at 57ca766bf1, before the new dolls), pose inputs, masks, padded
# inputs and masks; then the references, the smoothed inputs and the rigid ellipses (face, hands, feet).
# Run: bash men_mm6/setup.sh
set -e
cd "$(dirname "$0")/.."
declare -A ROW=([a]=38 [b]=40 [c]=42 [h]=44 [d]=46 [e]=47 [f]=48 [g]=49)
for m in a b c d e f g h; do
  r=${ROW[$m]}; W=work/men_mm6/male$m
  mkdir -p $W/mmerge $W/poses
  for n in $(python -c "import poses; print(' '.join(sorted(set(poses.assets($r).values()))))"); do
    git show 57ca766bf1:assets_dev/engine/icons_x2/$n.png > $W/mmerge/$n.png
  done
  python poses.py compose $r $W/mmerge $W/poses
  python girla_mm6/masks.py $r $W/mmerge $W/poses
  for p in A B C; do
    python girld_mm6/pad_frame.py pad $W/poses/in_pose$p.png $W/poses/inP_$p.png
    python girld_mm6/pad_frame.py pad $W/poses/mask_$p.png $W/poses/maskP_$p.png --fill 0
  done
  echo "male$m done"
done
python men_mm6/make_refs.py
python men_mm6/face_box.py
python men_mm6/parts.py
