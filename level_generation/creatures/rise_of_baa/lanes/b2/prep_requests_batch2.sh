#!/usr/bin/env bash
# Lane B2 (T->R): cleaned uploads and Meshy requests for griffin A (C waits for M2's round 2), roc A and C (locked
# layout uv_rob2). Hydra A waits for its locked layout. Pays nothing.
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
prep=$c/rise_of_baa/lanes/b2/prep_masters.py
rec=$c/rise_of_baa/lanes/b2/record_uploads.py
p=$c/rob_griffin_claude
python3 "$prep" "$p" references_hd masters_a body_a texturing/uv_rob1_body_upload.glb
python3 "$rec" "$p" body_a
p=$c/rob_roc_claude
python3 "$prep" "$p" references_hd masters_a body_a texturing/uv_rob2_body_upload.glb
python3 "$prep" "$p" references_hd/tier_c masters_c body_c texturing/uv_rob2_body_upload.glb
python3 "$rec" "$p" body_a body_c
