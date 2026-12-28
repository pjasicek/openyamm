set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
B=(/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P)
"${B[@]}" "$S/sculpt.py" -- "$@"
python3 -B "$S/export.py"
bash "$S/check_a3.sh"
