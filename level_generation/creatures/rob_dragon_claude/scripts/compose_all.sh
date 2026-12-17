#!/usr/bin/env bash
# rob_dragon T2R (lane B3): compose the three tier-A texture sets (dragon_compose.py with each set's texpass config).
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dragon_claude
TEXPASS=texpass.json python3 "$P/scripts/dragon_compose.py" body | cut -c1-160
TEXPASS=texpass_wings.json python3 "$P/scripts/dragon_compose.py" wings | cut -c1-160
TEXPASS=texpass_head.json python3 "$P/scripts/dragon_compose.py" head | cut -c1-160
