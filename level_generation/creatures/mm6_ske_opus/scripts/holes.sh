#!/usr/bin/env bash
# holes.sh: see-through check of every clip on work/tools/export/ske.glb -> work/holes.txt; two at a time
P="$(cd "$(dirname "$0")/.." && pwd)"; T="$P/work/tmp"
for k in "Standing Walking Running Sprint" "Attack Hit Fidget" "Death Dead"; do LOCAL=1 "$P/../opus_wave/wave_heavy.sh" g 4 /snap/bin/blender -b --factory-startup -t 3 -P "$P/../opus_wave/see_through.py" -- "$P/work/tools/export/ske.glb" $k > "$T/see_${k%% *}.txt" 2>&1 & while (( $(jobs -rp | wc -l) >= 1 )); do wait -n; done; done; wait
grep -h SEE "$T"/see_*.txt | tee "$P/work/holes.txt"
