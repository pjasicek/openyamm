#!/usr/bin/env bash
# Whip-only rerun from work/dv_c2.glb (fist done) through the floor step, then the flips and floor dips. Usage: whip_try.sh
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; G="$here/../claude_shared/gltf_venv/bin/python"; cd "$here"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
Q "$G" scripts/prefloor.py hide work/dv_c2.glb work/dv_c2h.glb | tail -1
Q "$G" ../claude_shared/floor/floor_fix.py work/dv_c2h.glb work/dv_c2f.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/prefloor.py show work/dv_c2f.glb work/dv_c2g.glb | tail -1
Q "$G" scripts/whip_keys.py work/dv_c2g.glb work/wt_c3.glb scripts/whip_cfg.json work/whip_keys.json | tail -1 | cut -c1-250
for c in AttackMelee Death; do
  echo "$c whip bones with key steps over 60 deg: $(Q "$G" scripts/key_flips.py work/wt_c3.glb $c 60 | grep -c Whip || true)"
done
Q "$G" scripts/whip_lows.py work/wt_c3.glb 0.004 AttackMelee Death Walking Running Taunt Fidget Hit2 Standing
