#!/usr/bin/env bash
# hemscan.sh: bow against the torn hem and string against the bones for a few turns of the bow in Hit and Attack -> work/tmp/hemscan.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python
while pgrep -f "[s]olve_all.sh Hit" > /dev/null; do sleep 2; done
t() { $V $P/scripts/panel.py $1 | grep "Bow cuts\|Bow.String" | cut -c1-90; $V $P/scripts/strbone.py $1 | grep -o "frames cut.*"; }
( for h in "0 5.2 1.1" "2 5.2 1.1" "4 5.2 1.1" "0 6.2 1.1"; do HT="$h" bash $P/scripts/solve_all.sh Hit > $P/work/tmp/solve_h.txt 2>&1; echo "Hit $h: $(t Hit | tr '\n' '|')"; done )  &
( for a in "-6 -10" "-3 -10" "-9 -10" "-6 -13" "-6 -7"; do YA=${a% *} YB=${a#* } bash $P/scripts/solve_all.sh Attack > $P/work/tmp/solve_a.txt 2>&1; echo "Attack YA YB $a: $(t Attack | tr '\n' '|') $(grep -m1 'contacts' $P/work/tmp/solve_a.txt)"; done ) &
wait; echo done
