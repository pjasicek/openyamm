#!/usr/bin/env bash
set -euo pipefail
python3 scripts/club_lods.py
python3 scripts/rig.py
python3 scripts/correction_lods.py
python3 scripts/far_paint.py
python3 scripts/gate_config.py
scripts/check_motion.sh
python3 scripts/metrics.py
python3 scripts/head_bob.py
python3 scripts/contacts.py
python3 scripts/fit_sheet.py
python3 scripts/bindings.py
python3 scripts/verify.py
python3 ../claude_shared/texture_quality.py export/mm7_m302.glb --by-bone --json review/texture.json
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py export/mm7_m302{,_club}.glb >review/winding.txt
python3 scripts/texture_lods.py
python3 scripts/camera.py
python3 scripts/viewer.py
