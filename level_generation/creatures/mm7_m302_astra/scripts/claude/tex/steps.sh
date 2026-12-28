#!/usr/bin/env bash
# steps.sh "script.py args" "a.py | b.py" "sh:<command>" ...: steps one after another, those joined by | at the same time. Run it through any.sh. Stops at the first error.
S=$(dirname "$(realpath "$0")"); X=$(readlink -f $S/../../../work/tex); export TMPDIR=$X/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
one() { local j t=$SECONDS l c; j=$(echo "$1" | sed 's/^ *//;s/ *$//'); l=$X/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | rev | cut -c1-90 | rev).log
  if [[ $j == sh:* ]]; then timeout 900 bash -c "${j#sh:}" > "$l" 2>&1; else timeout ${LIMIT:-900} /snap/bin/blender --background --factory-startup --threads ${TH:-4} --python-exit-code 1 --python "$S/${j%% *}" -- $( [[ $j == *" "* ]] && echo "${j#* }") > "$l" 2>&1; fi; c=$?
  { grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend|cloth)|Blender (quit|5)|heavy.sh|^SHOT|^Info: Saved|Registered|addon' "$l" | cut -c1-${W:-420} | tail -${N:-7}; echo "-- ${j:0:44} -> $c, $((SECONDS-t)) s"; }; return $c; }
for a in "$@"; do if [[ $a == sh:* ]]; then one "$a" || exit 1; else IFS='|' read -ra G <<< "$a"; ps=(); for g in "${G[@]}"; do one "$g" & ps+=($!); done; r=0; for p in "${ps[@]}"; do wait $p || r=1; done; [[ $r == 0 ]] || exit 1; fi; done
