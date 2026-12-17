#!/usr/bin/env bash
# T -> R phase, lane B1: the Meshy retextures of one family (10 credits each): body (retexture_body_<t>_v1 from
# requests/retexture_body_<t>.json on texturing/uv_rob1_body_upload.glb) and, where requests/retexture_head_<t>.json
# exists, head (retexture_head_<t>_v1 on texturing/uv_head1_body_upload.glb). Balance first; never resubmits: a job
# already in creature_3d_progress.json is only polled. Then polls each to the end and downloads.
# Prerequisites: the orchestrator's "masters accepted: <family>", locked layouts, t2r_prep_uploads.py.
# Usage: t2r_b1_submit.sh <family> [tier a] [kinds "body head"] [version v1]
# A version other than v1 (a re-run on a new layout or new masters) reads requests/retexture_<k>_<t>_<version>.json
# and requests/<masters dir>_<version>/, made by t2r_prep_uploads.py --tag <version>, and submits retexture_<k>_<t>_<version>.
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
f=$1; t=${2:-a}; kinds=${3:-body head}; ver=${4:-v1}
sx=""; [[ $ver == v1 ]] || sx="_$ver"
P=$C/rob_${f}_claude
tok=$(awk '{print $5}' "$P/work/before_t2r/lease_t2r.txt")
A="--project $P --token $tok"
declare -A UP=([body]=uv_rob1_body_upload.glb [head]=uv_head1_body_upload.glb)
declare -A DIR=([body]=masters_$t$sx [head]=head_masters_$t$sx)
run=()
for k in $kinds; do
  [[ -f $P/requests/retexture_${k}_$t$sx.json ]] || { echo "$k: no request, skipped"; continue; }
  [[ -f $P/texturing/${UP[$k]} ]] || { echo "$k: no upload ${UP[$k]}, stop"; exit 1; }
  for v in 01_front 02_back 03_left 04_right; do
    [[ -f $P/requests/${DIR[$k]}/$v.png ]] || { echo "$k: requests/${DIR[$k]}/$v.png missing, stop"; exit 1; }
  done
  run+=("$k")
done
$M $A balance 2>&1 | tail -4 | cut -c1-300
for k in "${run[@]}"; do
  job=retexture_${k}_${t}_$ver
  if grep -q "\"$job\"" "$P/creature_3d_progress.json"; then
    echo "$job already recorded: poll only"
  else
    $M $A submit --job "$job" --kind retexture --request "requests/retexture_${k}_$t$sx.json" --credits 10 2>&1 \
        | tail -2 | cut -c1-300
  fi
done
for k in "${run[@]}"; do
  job=retexture_${k}_${t}_$ver
  OUT=$P/work/poll_${k}_$t$sx.txt
  for i in $(seq 1 60); do
    $M $A poll --job "$job" --wait-seconds 40 2>&1 | tail -1 > "$OUT"
    grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' "$OUT" && break
  done
  echo "$job: $(cut -c1-300 "$OUT")"
  if grep -q SUCCEEDED "$OUT"; then
    $M $A download --job "$job" 2>&1 | tail -1 | cut -c1-200
  fi
done
