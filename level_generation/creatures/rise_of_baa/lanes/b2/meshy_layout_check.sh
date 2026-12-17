#!/usr/bin/env bash
# Lane B2: texture_quality.py on each returned Meshy GLB; its atlas, islands and stretch must equal the upload's
# (review/uv_t2r/<layout>_texq.json). Usage: meshy_layout_check.sh <family>:<layout>:<job> [...]
set -uo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for arg in "$@"; do
  IFS=: read -r f lay job <<< "$arg"
  p=$c/rob_${f}_claude
  echo "== $f $job (upload $lay)"
  python3 "$c/claude_shared/texture_quality.py" "$p/meshy/$job/model_urls_glb.glb" 2>&1 | head -n 1 | cut -c1-230
  python3 -c "import json; r = json.load(open('$p/review/uv_t2r/${lay}_texq.json')); print('upload', json.dumps(r)[:230])"
done
