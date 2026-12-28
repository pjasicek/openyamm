#!/usr/bin/env bash
# uvs.sh [quick]: UVs of both sets side by side; without quick their geometry then goes into the freeze (once).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions TMPDIR=$P/work/tmp
b() { timeout 3000 /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$P/scripts/uv.py" -- "$@" > "$P/work/logs/uv_$1.log" 2>&1; echo "uv $1 -> $?"; grep "UV_ATLAS\|^UV\|faces\|px/m\|Error\|Assert" "$P/work/logs/uv_$1.log" | cut -c1-900; }
b Body "$@" & b Head "$@" & wait
[[ ${1:-} == quick ]] || for s in Body Head; do [[ -e $P/work/frozen/geo_$s.npz ]] || cp "$P/work/geo_$s.npz" "$P/work/frozen/geo_$s.npz"; done
