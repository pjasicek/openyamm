#!/usr/bin/env bash
# Gait cadence study: anim_spider.py on rig_<tag>.blend with STRIDE / SPREAD env, export, leg crossing + floor.
# Usage: [env for anim_spider.py] gait_try.sh <tag> (copies rig_v4.blend to rig_<tag>.blend)
set -uo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
cp "$n/work/rig_v4.blend" "$n/work/rig_$tag.blend"
bash "$n/scripts/B.sh" anim_spider.py "$tag" > "$n/work/anim_$tag.log" 2>&1
grep "Error\|Traceback\|ABDOMEN\|YAW" "$n/work/anim_$tag.log" | head -5
grep "CLIP\|MISSES" "$n/work/anim_$tag.log" | grep "Walk2\|Run2\|Sprint" | cut -c1-220
bash "$n/scripts/B.sh" export_anim.py "$tag" > /dev/null 2>&1
"$G" "$n/scripts/leg_contacts.py" "$n/work/anim_$tag.glb" 2>&1 | grep -v Unexpected
"$G" "$n/scripts/abd_fit.py" "$n/work/anim_$tag.glb" 1,1,1,0,0 2>&1 | grep -v Unexpected
"$G" "$n/scripts/dead_pose.py" "$n/work/anim_$tag.glb" 2>&1 | grep -v Unexpected
"$G" "$n/scripts/floor_check.py" "$n/work/anim_$tag.glb" 2>&1 | grep -v Unexpected
