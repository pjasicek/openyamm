#!/usr/bin/env bash
# The sword swings on EBORA's skeleton (work/ebora_sword.glb, read by scripts/roles_pw.json as "sw"): the humanoid set's
# SwordAttackR2/R5/R6 retargeted by scripts/retarget_sword.py with the hand frames calibrated against the plate woman's
# own rest hands (HANDREF: any tier GLB after export, before the seat; the grafted hands are the same in every tier).
# Usage: scripts/make_sword_clips.sh [handref glb, default work/pwa_skirt_v1.glb]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
R=/home/pjasicek/github/OpenYAMM
HANDREF="${1:-$here/work/pwa_skirt_v1.glb}" python3 "$here/scripts/retarget_sword.py" \
  "$R/anim_library/humanoid_set/1Hand.glb" "$R/level_generation/creatures/mm9_ebora_claude/source/ebora/ebora.glb" \
  "$here/work/ebora_sword.glb" SwordAttackR2:swordR2 SwordAttackR5:swordR5 SwordAttackR6:swordR6 2>&1 | grep -v Warn
