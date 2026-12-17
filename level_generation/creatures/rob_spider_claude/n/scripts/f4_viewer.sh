#!/usr/bin/env bash
# Preview locally without overwriting the public manifest. Publish only after install.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
v=$n/review/viewer
r=$n/review
p=$n/export/rob_spider_widow.glb
G=$c/claude_shared/gltf_venv/bin/python
phase=${1:-f4}
[[ $phase == installed || $phase == f4 ]] || exit 2
target=viewer_$phase
if [[ $phase == installed ]]; then
    cmp "$p" "$c/../../assets_source/engine/models/rob_spider_widow.glb"
    p=$c/../../assets_source/engine/models/rob_spider_widow.glb
    target=viewer
else
    mkdir -p "$r/$target/feedback"
    cp "$v/feedback/user_feedback.json" "$r/$target/feedback/"
    cp "$v/index.html" "$v/review.js" "$r/$target/"
fi
cmp "$v/spider_a.glb" "$v/spider_a_s5.glb"
"$G" "$n/scripts/viewer_variants.py" "$p" "$phase"
VIEWER=$target python3 "$n/scripts/make_viewer_manifest.py" "$phase" \
    "spider_a=A Wolf Spider 734 (Maestro xm1202, cream and violet; rob_spider)=$v/spider_a_s5.glb" \
    "spider_b=B Dread Spider 733 (xm1203, black, red mark; rob_spider_widow)=$v/spider_b_$phase.glb" \
    "spider_c=C Black Widow 735 (xm1204, grey combed hair; rob_spider_widow)=$v/spider_c_$phase.glb"

