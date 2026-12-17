#!/usr/bin/env bash
# The first servant and devotee layout runs stopped after uv.py (a grep without a match under pipefail, fixed in
# l6_head_layout.sh): their layouts are kept (locked), only layout_check and the head AO run here.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
echo "== servant $(date +%T)"
bash $S/l6_head_layout.sh servant 67189d5cb3c743fdbbd677aed32b466a
echo "== devotee $(date +%T)"
bash $S/l6_head_layout.sh devotee 2b5b383759b74adc9942cbf2a99ecf87
echo "== done $(date +%T)"
