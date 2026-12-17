#!/usr/bin/env bash
# UV dump -> AO bake -> compose raw stage (log in work/texture_prep.log).
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
L=$n/work/texture_prep.log
: > "$L"
bash "$n/scripts/B.sh" dump_uv_spider.py v1 2>&1 | grep -v "^00:\|Unexpected" | tail -3 >> "$L"
CAP=16 bash "$n/scripts/B.sh" bake_ao_spider.py v1 2>&1 | grep -v "^00:\|Unexpected" | tail -3 >> "$L"
"$G" "$n/scripts/compose_spider.py" --stage raw 2>&1 | grep -v "Unexpected\|RuntimeWarning" | tail -5 >> "$L"
echo DONE >> "$L"
