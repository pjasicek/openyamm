#!/usr/bin/env bash
# Swap the staged viewer (review/viewer_stage) into the live one with atomic renames: the model first (new bytes under
# a temporary name, then rename), then the manifest whose ?v= hash makes open pages load the new model.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
V=$n/review/viewer; ST=$n/review/viewer_stage
cp "$ST/imp_a.glb" "$V/imp_a.glb.tmp"
mv -f "$V/imp_a.glb.tmp" "$V/imp_a.glb"
cp "$ST/manifest.json" "$V/manifest.json.tmp"
mv -f "$V/manifest.json.tmp" "$V/manifest.json"
sha256sum "$V/imp_a.glb" | cut -c1-12
grep -o '"revision": "[^"]*"' "$V/manifest.json" | head -1
