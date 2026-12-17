#!/usr/bin/env bash
# rob_dragon T2R (lane B3, orchestrator r3 ruling 2026-12-12): the belly, the back and tail spines and the head crest
# are cut by mesh location, not by A's paint colours. The base's own region mask (m182: ch0 body scales with the wing
# bones and edges, ch1 membranes, ch2 belly, ch3 back and tail spines with the head crest) is carried onto each new
# layout at the same surface points (scripts/resample.py, base GLB work/before_texpass/mm7_m182.glb), with the base
# colour for the before/after reading. Writes work/approved_{body,wings,head}_*.png.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dragon_claude
cd "$P/scripts"
TEXPASS=texpass.json python3 resample.py "$P/work/uv_body1.npz" "$P/work/approved_body"
TEXPASS=texpass_wings.json python3 resample.py "$P/work/uv_wings1.npz" "$P/work/approved_wings"
TEXPASS=texpass_head.json python3 resample.py "$P/work/uv_head2.npz" "$P/work/approved_head"
