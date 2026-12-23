#!/usr/bin/env bash
# The worker behind q.sh, inside one heavy slot.
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/work/tmp; export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")"); Q=$D/../work/queue; idle=0
while (( idle < 40 )); do
  f=$(ls "$Q" | grep '\.job$' | sort | head -1); if [[ -z $f ]]; then sleep 1; idle=$((idle+1)); continue; fi
  idle=0; b=$Q/${f%.job}; mv "$b.job" "$b.run"; : > "$b.out"
  while IFS= read -r j; do t=$SECONDS; l=$D/../work/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-90).log
    if [[ $j == sh:* ]]; then timeout 600 bash -c "${j#sh:}" > "$l" 2>&1; else timeout 600 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/${j%% *}" -- $( [[ $j == *" "* ]] && echo "${j#* }") > "$l" 2>&1; fi; c=$?
    { grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh|^SHOT|scratchpad|^Info: Saved' "$l" | cut -c1-600 | tail -9; echo "-- ${j:0:40} -> $c, $((SECONDS-t)) s"; } >> "$b.out"; [[ $c == 0 ]] || break
  done < "$b.run"; mv "$b.out" "$b.done"
done
