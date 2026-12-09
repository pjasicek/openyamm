#!/usr/bin/env bash
# Build one Kore tree species (species/<id>.json) with the shared textures (shared/, copied from MM8's trees_other):
#   conifer: envelope -> whorls of spray cards (conifer_build.py) -> impostor -> export -> link + validate -> review
#   sculpt:  hand-authored limbs + foliage pads (sculpt_build.py) -> impostor -> export -> ...
#   clump:   envelope -> Sapling tree with clumps (build_tree.py) -> LOD2 clump cards -> impostor -> export -> ...
# then lod_check.py, undergate.py and the stack sheet. [--install] installs through tools/install_model.py --world
# kore (common.install_args: output/kore/root until lane E's mount switch; KORE_ROOT overrides).
# Kore's rule: the whole build holds one of Kore's heavy slots, so it re-runs itself inside lane P's gate
# (kr_structures_claude/tools/p_heavy.sh, which holds a slot of kore/orchestrator/heavy_slot.sh); a tree's Blender
# jobs stay under 8 GB (KR_TREE_CAP overrides). Sub-workers run it with P_GATE=1 (gate 1).
# Usage: [P_GATE=1] build.sh <id> [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "${KR_TREE_SLOT:-}" ]]; then
  exec /home/pjasicek/github/OpenYAMM/level_generation/props/kr_structures_claude/tools/p_heavy.sh "${KR_TREE_CAP:-8}" \
    env KR_TREE_SLOT=1 "$here/build.sh" "$@"
fi
blender=/snap/bin/blender
id="$1"; shift
cd "$here/scripts"
kind=$(python3 -c "import common; print(common.load('$id')['kind'])")
start=$(date +%s)
python3 prepare.py "$id"
if [[ "$kind" == conifer ]]; then
  "$blender" --background --python-exit-code 1 --python conifer_build.py -- "$id" 2>&1 | grep -E "TINT|BRANCHES|CARDS|OCCLUSION|LEAVES|BARK|^LOD|Error|Traceback"
elif [[ "$kind" == sculpt ]]; then
  "$blender" --background --python-exit-code 1 --python sculpt_build.py -- "$id" 2>&1 | grep -E "TINT|LIMBS|PADS|CARDS|OCCLUSION|LEAVES|BARK|^LOD|Error|Traceback"
else
  if python3 -c "import common, sys; sys.exit(0 if common.load('$id')['crown'].get('moss') else 1)"; then
    python3 make_willow.py "$id"
  fi
  "$blender" --background --python-exit-code 1 --python build_tree.py -- "$id" 2>&1 | grep -E "TINT|BARK|CLUMPS|CARDS|OCCLUSION|LEAVES|MOSS|^LOD|Error|Traceback"
  "$blender" --background --python-exit-code 1 --python clump_cards.py -- "$id" 2>&1 | grep -E "CLUMP|Error|Traceback"
  python3 make_clump_atlas.py "$id"
  "$blender" --background --python-exit-code 1 --python clump_lod2.py -- "$id" 2>&1 | grep -E "LOD2|Error|Traceback"
fi
"$blender" --background --python-exit-code 1 --python bake_impostor.py -- "$id" 2>&1 | grep -E "IMPOSTOR|Error|Traceback"
python3 finish_impostor.py "$id"
python3 shrink_far_maps.py "$id"
"$blender" --background --python-exit-code 1 --python export_tree.py -- "$id" 2>&1 | grep -E "EXPORTED|Error|Traceback"
python3 post_process.py "$id" "$@" | tee "../work/$id/validation.txt"
python3 review.py "$id"
python3 lod_check.py "$id"
python3 undergate.py "$id" build
python3 stack_sheet.py "$id"
echo "BUILD $id done in $(( $(date +%s) - start )) s"
