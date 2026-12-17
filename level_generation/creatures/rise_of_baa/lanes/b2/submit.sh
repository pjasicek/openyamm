#!/usr/bin/env bash
# Lane B2 (T->R): Meshy retextures, 10 credits each, only after the orchestrator's go (masters accepted AND the
# Corrupted Angel pilot's paint accepted). Balance before each job; a job already recorded in the project's
# creature_3d_progress.json is never resubmitted, only polled; then poll to the end and download.
# Usage: submit.sh <family>:<stem>[,<stem>...] [...]   e.g. rat:body_a,body_c serpentfly:wing_a
#   job retexture_<stem>_v1 from requests/retexture_<stem>.json; token from <project>/work/lease_t2r.txt
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for arg in "$@"; do
  f=${arg%%:*}; stems=${arg#*:}
  P=$C/rob_${f}_claude
  A="--project $P --token $(cat "$P/work/lease_t2r.txt")"
  for s in ${stems//,/ }; do
    job=retexture_${s}_v1
    [[ -f $P/requests/retexture_$s.json ]] || { echo "$f $s: no request"; continue; }
    if grep -q "\"$job\"" "$P/creature_3d_progress.json"; then
      echo "$f $job already recorded: poll only"
    else
      $M $A balance 2>&1 | tail -n 2 | cut -c1-300
      $M $A submit --job "$job" --kind retexture --request "requests/retexture_$s.json" --credits 10 2>&1 \
          | tail -n 2 | cut -c1-300
    fi
  done
done
for arg in "$@"; do
  f=${arg%%:*}; stems=${arg#*:}
  P=$C/rob_${f}_claude
  A="--project $P --token $(cat "$P/work/lease_t2r.txt")"
  for s in ${stems//,/ }; do
    job=retexture_${s}_v1
    OUT=$P/work/poll_$s.txt
    for i in $(seq 1 60); do
      $M $A poll --job "$job" --wait-seconds 40 2>&1 | tail -n 1 > "$OUT"
      grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' "$OUT" && break
    done
    echo "$f $job: $(cut -c1-200 "$OUT")"
    if grep -q SUCCEEDED "$OUT"; then
      $M $A download --job "$job" 2>&1 | tail -n 1 | cut -c1-200
    fi
  done
done
