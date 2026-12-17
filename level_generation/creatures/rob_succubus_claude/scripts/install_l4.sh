#!/usr/bin/env bash
# install_l4.sh: install the Witch and the Succubus with their held props (coordinator 2026-12-11: go for Witch v8 and
# Succubus v7). Run from anywhere; the all-worlds validation runs after it through
# rise_of_baa/scripts/validate_after_build.sh (it waits for builds of the shared tree).
set -uo pipefail
cd /home/pjasicek/github/OpenYAMM
C=level_generation/creatures
for f in $C/rob_witch_claude/export/rob_witch.glb $C/rob_witch_claude/export/rob_witch_wand.glb \
         $C/rob_succubus_claude/export/rob_succubus.glb $C/rob_succubus_claude/export/rob_succubus_staff.glb; do
  echo "== install $f"
  python3 tools/install_model.py "$f" --engine 2>&1 | tail -4
  echo "exit ${PIPESTATUS[0]}"
done
for n in rob_witch rob_witch_wand rob_succubus rob_succubus_staff; do
  sha256sum assets_source/engine/models/$n.glb
  ls -la assets_dev/engine/models/$n.glb 2>&1
done
