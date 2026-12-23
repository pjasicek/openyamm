#!/usr/bin/env bash
# render_sheets.sh [names]: sheets_render.py in three Blenders at once
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; W=$D/../../opus_wave
run() { b=(/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/sheets_render.py" -- "${@:2}"); "$W/on_server.sh" "${b[@]}" > "$L/sheets_$1.log" 2>&1; [[ $? == 0 ]] || "$W/heavy3.sh" 6 "${b[@]}" > "$L/sheets_$1.log" 2>&1; grep "SHEET\|Error" "$L/sheets_$1.log"; }
if [[ $# -gt 0 ]]; then run x "$@"; else run a vest trousers sleeve armour legs & run b belt helmet plume locks arm & run c hands face head sword & wait; fi
