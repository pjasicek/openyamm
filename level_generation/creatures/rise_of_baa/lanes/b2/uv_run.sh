#!/usr/bin/env bash
# Lane B2 (T->R): new LOD0 layouts with the texpass toolkit's uv.py (claude_shared/uv_atlas.py defaults: PartUV,
# seam pass, sparrow), one headless Blender run at a time through heavyslot. Refuses an existing layout (locked).
# Usage: uv_run.sh <family>[@<texpass config>]:<out name>[:<unwrap key=value>,...] [...]   token from <project>/work/lease_t2r.txt
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
for arg in "$@"; do
  spec=${arg%%:*}
  rest=${arg#*:}
  out=${rest%%:*}
  opts=()
  if [[ $rest == *:* ]]; then IFS=, read -r -a opts <<< "${rest#*:}"; fi
  f=${spec%%@*}
  cfg=texpass.json
  [[ $spec == *@* ]] && cfg=${spec#*@}
  p=$c/rob_${f}_claude
  token=$(cat "$p/work/lease_t2r.txt")
  if [[ -f "$p/work/$out.npz" ]]; then
    echo "== $f $out: layout exists (locked), skipped"
    continue
  fi
  echo "== $f $out ($cfg): uv $(date +%H:%M:%S)"
  TEXPASS=$cfg "$c/rise_of_baa/scripts/heavyslot.sh" 16 "$repo/tools/run_creature_blender.sh" --token "$token" \
      "level_generation/creatures/rob_${f}_claude/scripts/uv.py" "out=$out" "${opts[@]}" > "$p/work/$out.log" 2>&1
  echo "exit $? $(date +%H:%M:%S)"
  grep -E "UV_ATLAS|UPLOAD|Error|error" "$p/work/$out.log" | cut -c1-300 | tail -8
done
