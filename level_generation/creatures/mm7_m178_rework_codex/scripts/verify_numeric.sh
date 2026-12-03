set -eu
p=level_generation/creatures/mm7_m178_rework_codex
sh="$p/../claude_shared"
bash "$p/scripts/audit.sh" after
python3 "$p/scripts/dense.py" after
python3 "$sh/detached_parts_audit.py" "$p/export/mm7_m178.glb" --fps 48 --json "$p/review/after/parts.json" > "$p/review/after/parts.log"
for side in before after; do
    f="$p/export/mm7_m178.glb"
    if test "$side" = before; then f="$p/work/before_rework/mm7_m178.glb"; fi
    python3 "$sh/bone_length_audit.py" "$f" > "$p/review/$side/bone-lengths.txt"
    python3 tools/normal_map_convention.py --check "$f" > "$p/review/$side/normals.txt"
done
python3 "$p/scripts/silhouettes.py"
python3 "$p/scripts/colour.py"
python3 "$p/scripts/features.py"
