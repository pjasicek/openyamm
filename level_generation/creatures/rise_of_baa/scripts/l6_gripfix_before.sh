#!/usr/bin/env bash
# Lane L6 grip fixes, step 0: keep the pre-fix exports (work/before/rob_<f>_pre_grip.glb, once), check the project
# viewers were built from them (manifest source_sha256), and write the before grip sheets (L7's grip_sheet.py on the
# current viewer GLBs, every clip at 48 fps) to review/gates/grip/before_<prop>.png/.json.
set -uo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
GS=$C/rob_crusader_claude/scripts/grip_sheet.py
run() {  # family tier hand finger prop
    P=$C/rob_$1_claude
    mkdir -p "$P/work/before" "$P/review/gates/grip"
    if [ ! -e "$P/work/before/rob_$1_pre_grip.glb" ]; then cp -p "$P/export/rob_$1.glb" "$P/work/before/rob_$1_pre_grip.glb"; fi
    want=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['source_sha256'])" "$P/review/viewer/manifest.json")
    have=$(sha256sum "$P/work/before/rob_$1_pre_grip.glb" | cut -d' ' -f1)
    echo "== $1: viewer source matches pre-fix export: $([ "$want" = "$have" ] && echo yes || echo NO)"
    timeout 2400 python3 "$GS" "$P/review/viewer/rob_$1_$2_candidate.glb" "$P/review/gates/grip/before_$5" \
        --hand "$3" --prop "$5" --finger "$4" 2>&1 | grep -v Warning | tail -14 | cut -c1-220
}
run "$@"
