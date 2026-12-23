#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/work/tmp; mkdir -p "$TMPDIR"
# rend.sh "script args" ...: Blender pictures and gates side by side, each through run.sh (second machine first).
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus
one() { local j="$1" c l; l="$D/work/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-110).out"; TAIL=200 "$D/scripts/run.sh" "$j" > "$l" 2>&1; c=$?; echo "== $j -> $c"; grep -E "^==.*frames|^   |^SEE|^GATE|Error" "$l" | cut -c1-${CUT:-280}; return $c; }
p=""; for j in "$@"; do one "$j" & p="$p $!"; sleep .3; done; r=0; for x in $p; do wait $x || r=1; done; exit $r
