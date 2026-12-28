set -eu
S=$(dirname "$0")
P=$(dirname "$S")
B=$P/review/stop_b
export OMP_NUM_THREADS=5
if [ "${1:-}" = paint ]; then
    python3 -B "$S/palettes.py" > "$B/palettes.txt"
    python3 -B "$S/compose.py" > "$B/paint.txt"
fi
"$P/../lod_repair_claude/venv/bin/python" -B "$S/far.py" > "$B/far.txt"
python3 -B "$S/transfer.py" > "$B/transfer.txt"
python3 -B "$S/finish.py" > "$B/package.txt"
python3 -B "$S/check_glb.py" "$P/export/mm7_m302.glb" "$P/ready/mm7_m302_club.glb" > "$B/check.txt"
python3 -B "$S/rows.py" > "$B/rows.txt"
python3 -B "$S/wax_probe.py" > "$B/wax.txt"
python3 -B "$S/texture_quality.py" "$P/export/mm7_m302.glb" --json "$B/quality.json" > "$B/quality.txt"
python3 -B "$S/draw.py" preview
python3 -B "$S/plates.py" looks_sheet turntable levels > "$B/diameters.txt"
