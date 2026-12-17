#!/usr/bin/env bash
# T -> R phase, lane B1: claim the family leases (identity engine:rob_<family>, owner rob_t2r_B1) and keep each token
# in <project>/work/before_t2r/lease_t2r.txt. A family whose lease file exists is skipped.
# Usage: t2r_b1_claim.sh <family> [...]
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
for f in "$@"; do
  P=$C/rob_${f}_claude
  mkdir -p "$P/work/before_t2r"
  if [[ -f "$P/work/before_t2r/lease_t2r.txt" ]]; then
    echo "== $f: lease file exists"; cat "$P/work/before_t2r/lease_t2r.txt"; continue
  fi
  out=$(python3 "$R/tools/creature_workspace.py" claim --project "$P" --identity "engine:rob_${f}" --owner rob_t2r_B1)
  echo "claim $f: exit $?"
  tok=$(echo "$out" | python3 -c "import json, sys; print(json.load(sys.stdin)['token'])")
  echo "engine:rob_${f} owner rob_t2r_B1 token $tok claimed $(date -u +%Y-%m-%dT%H:%MZ)" > "$P/work/before_t2r/lease_t2r.txt"
  cat "$P/work/before_t2r/lease_t2r.txt"
done
