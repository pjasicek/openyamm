#!/usr/bin/env bash
# The coordinator's grip audit on one tier's candidate, with the audit's own tools (rise_of_baa/grip_audit_20261211.md
# §7): a fix row plate_woman_n_<t> in grip_audit/fixes/fix_list.tsv (added once) pointing at the grip-named copy of
# export/<name>.glb (grip_names.py: L/R mirrored, EBORA's empty Finger joints hidden) and export/<name>_sword.glb on
# node Sword; the gate over every clip at 48 fps into grip_audit/runs/<tag>.json/.txt; the review viewer and the
# textured close-up sheet (grip_audit/fixes/<tag>_sheet.png; needs the review server on 127.0.0.1:8912).
# Usage: scripts/grip_audit_pw.sh <tier a|b|c>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; R="$repo/level_generation/creatures/rise_of_baa"
t="$1"; tag="plate_woman_n_$t"; name=rob_plate_woman; [[ "$t" != a ]] && name=rob_plate_woman_$t
rel=level_generation/creatures/rob_plate_woman_n_claude
python3 "$here/scripts/grip_names.py" "$here/export/$name.glb" "$here/work/${name}_gripnames.glb" --to-grip | tail -1
declare -A SW=([a]="curved sabre (own, Meshy)" [b]="wavy sword (own, Meshy)" [c]="straight sword (own, Meshy)")
if ! grep -q "^$tag	" "$R/grip_audit/fixes/fix_list.tsv"; then
  printf '%s\tfix\trob_plate_woman N tier %s (L10 candidate)\t%s\tR\t%s/work/%s_gripnames.glb\t%s/export/%s_sword.glb\tSword\n' \
    "$tag" "${t^^}" "${SW[$t]}" "$rel" "$name" "$rel" "$name" >> "$R/grip_audit/fixes/fix_list.tsv"
fi
mkdir -p "$R/grip_audit/runs"
"$G" "$R/scripts/grip_audit_gate.py" "$here/work/${name}_gripnames.glb" --side R --prop "$here/export/${name}_sword.glb" \
  --node Sword --json "$R/grip_audit/runs/$tag.json" > "$R/grip_audit/runs/$tag.txt" 2>&1
echo "GATE $tag exit $?"; grep -vE "Warning|warn" "$R/grip_audit/runs/$tag.txt" | tail -12 | cut -c1-240
"$G" "$R/scripts/grip_audit_viewer.py" "$tag" 2>&1 | tail -1
timeout 900 python3 "$R/scripts/grip_audit_shots.py" "$tag" 2>&1 | tail -2
