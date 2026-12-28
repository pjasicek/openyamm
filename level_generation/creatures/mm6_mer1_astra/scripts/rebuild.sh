#!/usr/bin/env bash
# Clean build of the grey model from its inputs. rebuild.sh [head] [hands] [cloth] [garment] [clips]; without a word: everything. Later steps always follow the first one named.
set -eo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra; S=$P/scripts; T=$P/work/tmp; A=${1:-head}
at() { [[ " $1 " == *" $A "* ]]; }
if at "head"; then python3 $S/head.py | tail -1; python3 $S/headlow.py n=3040 | tail -1; python3 $S/hair.py | tail -1; fi
if at "head cloth"; then python3 $S/plain.py | tail -1; bash $T/sim.sh tunic 45 2>&1 | grep -i "topology\|move\|error" || true; bash $T/sim.sh skirt 45 2>&1 | grep -i "move\|error" || true; fi
if at "head cloth garment"; then python3 $S/garment.py | tail -3 | cut -c1-200; python3 $S/gear.py | grep "purse\|GEAR" | cut -c1-200; fi
if at "head cloth garment hands"; then python3 $S/hands.py | tail -1 | cut -c1-120; python3 $S/handlow.py n=1160 | tail -1 | cut -c1-200; fi
if at "head cloth garment hands mesh"; then python3 $S/assemble.py | grep LOD0 | cut -c1-120; ONLY0=1 python3 $S/export.py | tail -1 | cut -c1-120; fi
python3 $S/blow.py C $P/work/attack_claude.npz > $T/blow.log 2>&1
python3 -u $S/fixclips.py > $T/fix.log 2>&1
ONLY0=1 python3 $S/export.py | tail -1 | cut -c1-160
echo REBUILD DONE
