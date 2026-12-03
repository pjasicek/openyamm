set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/dense.py"
for s in before after; do
    f="$p/export/mm7_m178.glb"
    if test "$s" = before; then f="$p/work/before_rework/mm7_m178.glb"; fi
    python3 "$p/../claude_shared/detached_parts_audit.py" "$f" --fps 48 --json "$p/review/$s/parts.json" > "$p/review/$s/parts.log"
done
