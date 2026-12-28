set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/stop_a
bash "$S/build.sh" "$@"
python3 -B "$S/attack/energy.py" mm7_m302_astra mm7_m302.glb "$P/../../../assets_source/worlds/mm7/models/mm7_m302_club.glb" R .667 > "$R/energy_attack.txt"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/contact.py" -- > "$R/contact.txt"
