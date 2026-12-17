#!/usr/bin/env bash
# Lane B2 (T->R): cleaned uploads and Meshy requests for the serpentfly body A and C on its locked layout uv_rob3
# (the wings' requests are from prep_requests_batch1.sh). Pays nothing.
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
prep=$c/rise_of_baa/lanes/b2/prep_masters.py
rec=$c/rise_of_baa/lanes/b2/record_uploads.py
p=$c/rob_serpentfly_claude
python3 "$prep" "$p" references_hd masters_a body_a texturing/uv_rob3_body_upload.glb
python3 "$prep" "$p" references_hd/tier_c masters_c body_c texturing/uv_rob3_body_upload.glb
python3 "$rec" "$p" body_a body_c wing_a wing_c
