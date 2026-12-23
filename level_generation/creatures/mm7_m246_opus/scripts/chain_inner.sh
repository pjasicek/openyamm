#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# Runs inside one slot: "script args" one after another, stops at the first failure. "shots:<blend>:<spec>;<spec>" makes pictures.
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
for j in "$@"; do
  if [[ $j == shots:* ]]; then b=${j#shots:}; blend=${b%%:*}; IFS=';' read -ra S <<< "${b#*:}"; a=(); for x in "${S[@]}"; do set -- $x; o=$1; shift; a+=("$R/review/$o.png $*"); done; set -- shots.py "$R/work/$blend.blend" "${a[@]}"; n=shots_$blend; else set -- $j; n=${j//[^A-Za-z0-9]/_}; fi
  s=$1; shift; l="$R/work/logs/$n.log"; timeout ${LIMIT:-600} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; c=$?
  echo "== $n -> $c"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|^Info' "$l" | tail -n ${T:-6} | cut -c1-700; [[ $c == 0 ]] || exit $c
done
