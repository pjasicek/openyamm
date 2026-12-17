#!/usr/bin/env bash
# Whip simulation only (from work/dv_c2g.glb) with a config, then kink stats and whip lows. Usage: whip_eval.sh <cfg json>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; G="$here/../claude_shared/gltf_venv/bin/python"; cd "$here"
WHIP_DUMP=work/whipdump/d "$G" scripts/whip_keys.py work/dv_c2g.glb work/wt_c3.glb "$1" work/whip_keys_try.json 2>&1 | tail -1 | cut -c1-330
for c in Standing Walking Running AttackMelee AttackMelee2 Death Hit Taunt; do
  echo -n "$c "; python3 scripts/whip_dump_stats.py work/whipdump/d_$c.npz | awk '{b=$3; s=$6+0; if(b>mb)mb=b; if(s>ms)ms=s; if(b>120)n++} END {print "maxbend",mb,"frames>120deg",n+0,"maxstep_cm",ms, "of", NR}'
done
"$G" scripts/whip_lows.py work/wt_c3.glb 0.004 AttackMelee Death Hit 2>&1 | grep -v Unexpected
