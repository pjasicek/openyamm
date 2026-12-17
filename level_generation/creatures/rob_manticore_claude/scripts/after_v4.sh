#!/usr/bin/env bash
# After runtime v4 (wing blotches painted out, inside-out body pieces flipped): checks, the three-tier viewer and the
# sheets (viewer_v3.sh writes review/sheet_<t>_v3.png; they are renamed _v4 here).
set -uo pipefail
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
bash "$p/scripts/run_checks_ma.sh" v4 > "$p/work/checks_v4.log" 2>&1
bash "$p/scripts/viewer_v3.sh"
for t in a b c; do
  mv "$p/review/sheet_${t}_v3.png" "$p/review/sheet_${t}_v4.png"
done
ls -la "$p/review/"sheet_*_v4.png
