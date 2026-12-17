#!/usr/bin/env bash
# Lane L6: submit body retextures once each (10 credits each), then poll each to the end and download.
# Never resubmits: a job already recorded in the project's creature_3d_progress.json is only polled.
# Usage: l6_submit.sh <family>:<lease token>:<tier>[,<tier>...] [...]   e.g. servant:<token>:a crossbowman:<token>:b,c
# Jobs: retexture_body_<tier>_v1 from requests/retexture_body_<tier>.json (upload texturing/uv_rob1_body_upload.glb).
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
balance_done=
for arg in "$@"; do
  IFS=: read -r f token tiers <<< "$arg"
  P=$C/rob_${f}_claude
  A="--project $P --token $token"
  if [[ -z $balance_done ]]; then
    $M $A balance 2>&1 | tail -4 | cut -c1-300
    balance_done=1
  fi
  for t in ${tiers//,/ }; do
    job=retexture_body_${t}_v1
    [[ -f $P/texturing/uv_rob1_body_upload.glb ]] || { echo "$f: no upload yet"; continue; }
    if grep -q "\"$job\"" "$P/creature_3d_progress.json"; then
      echo "$f $job already recorded: poll only"
    else
      $M $A submit --job "$job" --kind retexture --request "requests/retexture_body_$t.json" --credits 10 2>&1 \
          | tail -2 | cut -c1-300
    fi
  done
done
for arg in "$@"; do
  IFS=: read -r f token tiers <<< "$arg"
  P=$C/rob_${f}_claude
  A="--project $P --token $token"
  for t in ${tiers//,/ }; do
    job=retexture_body_${t}_v1
    OUT=$P/work/poll_body_$t.txt
    for i in $(seq 1 60); do
      $M $A poll --job "$job" --wait-seconds 40 2>&1 | tail -1 > "$OUT"
      if grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' "$OUT"; then
        break
      fi
    done
    echo "$f $job: $(cut -c1-200 "$OUT")"
    if grep -q SUCCEEDED "$OUT"; then
      $M $A download --job "$job" 2>&1 | tail -1 | cut -c1-200
    fi
  done
done
