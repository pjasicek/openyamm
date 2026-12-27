#!/bin/bash
# everything from the detailed shape to the gates and shared checks: all.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; T=$P/work/tmp
for s in suit hair; do "$P/py" $s.py > "$T/$s.log" 2>&1 || { tail -5 "$T/$s.log" | cut -c1-400; echo "$s FAILED"; exit 1; }; done
bash "$P/scripts/full.sh" low || exit 1
bash "$P/scripts/checks.sh"
