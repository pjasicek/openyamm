#!/bin/bash
# Renders every guild OBJ under review/models/<label>/ into review/models/<label>/textured/ (render_obj.py views).
# Each Blender run is capped at 4 GB with no swap in its own scope, as tools/heavy.sh does; heavy.sh itself is used
# when HEAVY=1 (it also waits for free memory and for swap below half).
P=/home/pjasicek/github/OpenYAMM/level_generation/projects/arcane_guilds
labels=("$@")
if [ ${#labels[@]} -eq 0 ]; then
    labels=(mm6 mm7_harmondale mm7_bracada mm8)
fi
for label in "${labels[@]}"; do
    obj=$P/review/models/$label/${label}_guild.obj
    out=$P/review/models/$label/textured
    run=(/snap/bin/blender --background --factory-startup --python-exit-code 1 --python "$P/tools/render_obj.py" --
         "$obj" "$out")
    if [ "${HEAVY:-0}" = 1 ]; then
        /home/pjasicek/github/OpenYAMM/tools/heavy.sh 16 "${run[@]}" 2>&1 | grep -E "RENDERED|Error"
    else
        systemd-run --user --scope --quiet --collect -p MemoryMax=4G -p MemorySwapMax=0 -- "${run[@]}" 2>&1 \
            | grep -E "RENDERED|Error"
    fi
done
