#!/usr/bin/env bash
# kr_orchid_bank after finish.sh's bake and maps: split into the bed and its blooms (bloom_split.py), finalize both,
# the blooms' looping `sway` clip (add_sway.py), winding, measures, review strips (rest and mid-sway are the same
# silhouette; the strip shows the rest). Usage: scripts/finish_bloom.sh <prop>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
slot="$here/scripts/vp_slot.sh"
blender=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
name=$1
work="$here/work/$name"
cd "$here"
"$slot" 16 "${blender[@]}" --python scripts/bloom_split.py -- "$name" > "$work/split.log" 2>&1
grep -E "SPLIT|EXPORTED|Error|Traceback" "$work/split.log" || true
python3 scripts/finalize.py "$name"
python3 scripts/finalize.py "$name" "${name}_bloom"
python3 scripts/add_sway.py "export/${name}_bloom.glb" "$work/pivot.json" 1.8 3.0
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "export/$name.glb" "export/${name}_bloom.glb" | tail -2
python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" "export/${name}_bloom.glb" --json "$work/quality_bloom.json" | tail -2
"$slot" 16 "${blender[@]}" --python scripts/views.py -- "export/$name.glb,export/${name}_bloom.glb" "review/${name}_tex.png" tex 420 > "$work/views.log" 2>&1
grep VIEWS "$work/views.log" || true
