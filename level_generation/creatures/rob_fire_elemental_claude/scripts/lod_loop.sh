#!/usr/bin/env bash
# Body LOD1 and LOD2 with no face off its LOD0 chart, one level at a time: lods_fe.py (seams held) at the level's
# target, splice, reduction_uv_audit.py; then rounds that also hold the LOD0 vertices around that level's escaping
# body faces (lod_escape_points.py, a protect list per level) until the audit finds none. A round whose triangles grow
# over 15 % above the target is refused (the previous round's mesh is kept). Writes work/body_lod1.npz and
# work/body_lod2.npz. The flame cage keeps mm6_fie1's hand-built LODs (its Fringe "escapes" are the audit reading its
# tiled UVs: the same counts on LOD0 and on the installed base).
# Usage: scripts/lod_loop.sh [lod1 triangles, default 3200] [lod2 triangles, default 2800]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
targets=("${1:-3200}" "${2:-2800}")
for level in 1 2; do
  target=${targets[$((level - 1))]}
  pts=$here/work/lod${level}_protect.json
  echo "[]" > "$pts"
  for round in 1 2 3 4 5 6; do
    log=$("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$repo/tools/run_creature_blender.sh" \
      --token 01a1d8d70ec646c495c233c6f143ae40 level_generation/creatures/rob_fire_elemental_claude/scripts/lods_fe.py \
      "$here/work/uv_v1s.blend" "$here/work/lvl$level" "$target" "$pts" | sed 's/Blender log: //')
    got=$(grep -o "got [0-9]*" "$log" | awk '{print $2}')
    echo "LEVEL $level ROUND $round triangles $got (target $target)"
    if [ "$got" -gt $((target * 115 / 100)) ]; then
      echo "LEVEL $level: round $round over budget, keeping round $((round - 1))"; break
    fi
    cp "$here/work/lvl${level}_lod1.npz" "$here/work/body_lod${level}.npz"
    python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
      "$here/work/lodloop.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" "$here/work/body_lod2.npz" \
      a="$here/textures/rob_a" b="$here/textures/rob_b" c="$here/textures/rob_c" > /dev/null
    "$G" "$repo/level_generation/creatures/claude_shared/reduction_uv_audit.py" "$here/work/lodloop.glb" \
      "$here/work/lodloop.glb" --json "$here/work/lod_audit.json" 2>&1 | grep "LOD$level Rob_FE" | cut -c1-150
    n=$(python3 -c "import json; d=json.load(open('$here/work/lod_audit.json')); print(sum(p['escaping'] for p in list(d['nodes'].values())[0][$level] if p['material'].startswith('Rob_FE')))")
    echo "LEVEL $level ROUND $round escaping $n"
    [[ "$n" == "0" ]] && break
    python3 "$here/scripts/lod_escape_points.py" "$here/work/lod_audit.json" "$here/work/lodloop.glb.splice.json" \
      "$pts" --level "$level"
  done
done
