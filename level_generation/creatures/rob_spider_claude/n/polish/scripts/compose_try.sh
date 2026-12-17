#!/usr/bin/env bash
# Spider texture polish (rob_POLISH): compose raw + final (no Blender), detail ratios against Meshy's paint, UV crops
# of r5 against the new base colour (legs, abdomen). Usage: compose_try.sh <tag> [--final-only]
set -euo pipefail
tag=$1; only=${2:-}
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
T=$n/textures; B=$n/work/before_polish/textures; P=$n/polish
PEEK=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n/polish/scripts/peek.py
if [[ "$only" != "--final-only" ]]; then
  "$G" "$n/scripts/compose_spider.py" --stage raw 2>&1 | grep "RAW\|Error\|Trace"
fi
"$G" "$n/scripts/compose_spider.py" --stage final 2>&1 | grep -v "Unexpected\|RuntimeWarning" | grep "CLASSES\|FINAL\|MARK\|NORMAL\|Error\|Trace\|line"
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/detail_ratio.py "$T/spider_raw.png" \
  "$T/spider_basecolor.png" "$n/work/texels_2k.npz" "$T/spider_material_classes.png:4" "$T/spider_material_classes.png:1"
mkdir -p "$P/$tag"
python3 "$PEEK" "$P/$tag/legs.png" 0.45 0.45 0.65 0.65 "$T/spider_raw.png" "$B/spider_basecolor.png" "$T/spider_basecolor.png" --size 600
python3 "$PEEK" "$P/$tag/abd.png" 0.13 0.26 0.28 0.41 "$T/spider_raw.png" "$B/spider_basecolor.png" "$T/spider_basecolor.png" --size 600
python3 "$PEEK" "$P/$tag/rough.png" 0.45 0.45 0.65 0.65 "$B/spider_metal_rough_1k.png" "$T/spider_metal_rough_1k.png" --size 600
