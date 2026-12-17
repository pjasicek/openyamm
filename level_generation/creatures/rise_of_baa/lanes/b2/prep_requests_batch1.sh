#!/usr/bin/env bash
# Lane B2 (T->R): cleaned uploads and Meshy request files for the families whose masters are accepted (rat, bat,
# serpentfly: tiers A and C). Pays nothing. The serpentfly body request waits for its locked layout.
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
prep=$c/rise_of_baa/lanes/b2/prep_masters.py
for f in rat bat; do
  p=$c/rob_${f}_claude
  echo "== $f A"; python3 "$prep" "$p" references_hd masters_a body_a texturing/uv_rob1_body_upload.glb
  echo "== $f C"; python3 "$prep" "$p" references_hd/tier_c masters_c body_c texturing/uv_rob1_body_upload.glb
done
p=$c/rob_serpentfly_claude
echo "== serpentfly wings A"; python3 "$prep" "$p" references_hd masters_a wing_a texturing/uv_wing1_body_upload.glb
echo "== serpentfly wings C"; python3 "$prep" "$p" references_hd/tier_c masters_c wing_c texturing/uv_wing1_body_upload.glb
