#!/usr/bin/env bash
# Lane L6: the installed Prophet's row and viewer show the halo from its installed source (row refill, publish,
# viewer rebuild, check_viewer, composite check of the family).
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_prophet_claude
python3 "$S/l6_row_fill.py" prophet
python3 "$S/publish_row.py" prophet
python3 "$S/rob_review_viewer.py" prophet | tail -1
python3 "$S/l6_install_record.py" --focus prophet
node "$C/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_prophet_claude/review/viewer/" \
    > "$P/work/check_viewer_installed.log" 2>&1 || true
grep -E '"switched"|"failed"' "$P/work/check_viewer_installed.log"
python3 "$S/publish_row.py" prophet
ONLY=prophet timeout 600 node "$S/check_composite_only.mjs" "http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/" 60 \
    > "$P/work/check_composite_installed.log" 2>&1 || true
grep -E '"ready"|errorHidden|consoleErrors' "$P/work/check_composite_installed.log"
python3 -c "import json; r = [r for r in json.load(open('$C/rise_of_baa/viewer/families.json'))['families'] if r['id'] == 'prophet'][0]; print(r['tiers'][0]['prop'])"
grep -o '"[^"]*halo[^"]*"' "$P/review/viewer/manifest.json" | head -3
