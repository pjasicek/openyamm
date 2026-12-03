#!/bin/bash
set -eu
bash scripts/audits.sh after
c=../claude_shared
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py export/mm6_bh.glb > review/logs/winding.log
python3 "$c/flat_shading_check.py" export/mm6_bh.glb > review/logs/shading.log
python3 "$c/detached_parts_audit.py" export/mm6_bh.glb --fps 48 --json review/after/attachments.json > review/logs/attachments.log
