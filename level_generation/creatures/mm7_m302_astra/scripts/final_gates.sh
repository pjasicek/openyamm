set -eu
S=$(dirname "$0")
P=$(dirname "$S")
B=$P/export/mm7_m302.glb
R=$P/review/stop_b
python3 -B "$S/check_glb.py" "$B" "$P/ready/mm7_m302_club.glb" > "$R/check.txt"
python3 -B "$S/gait_gate.py" "$B" > "$R/sway.txt"
python3 -B "$S/scan.py" "$B" > "$R/scan.txt"
python3 -B "$S/metrics.py" > "$R/metrics.txt"
python3 -B "$S/sections.py" > "$R/sections.txt"
python3 -B "$S/attack/energy.py" mm7_m302_astra mm7_m302.glb "$P/ready/mm7_m302_club.glb" R .667 > "$R/energy_attack.txt"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/contact.py" -- > "$R/contact.txt"
bash "$S/gates.sh" stop_b
