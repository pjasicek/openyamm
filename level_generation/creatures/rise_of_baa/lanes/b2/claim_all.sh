#!/usr/bin/env bash
# Lane B2 (T->R builds): claim the six family projects (owner rob_t2r_B2), token into <project>/work/lease_t2r.txt.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
for f in rat bat serpentfly griffin roc hydra; do
  p=$c/rob_${f}_claude
  mkdir -p "$p/work"
  out=$(python3 "$repo/tools/creature_workspace.py" claim --project "$p" --identity "engine:rob_$f" \
        --owner rob_t2r_B2 --budget 30 2>&1)
  echo "== $f: $out"
  tok=$(printf '%s\n' "$out" | grep -oE '[0-9a-f]{32}' | head -1)
  if [[ -n "$tok" ]]; then echo "$tok" > "$p/work/lease_t2r.txt"; fi
done
