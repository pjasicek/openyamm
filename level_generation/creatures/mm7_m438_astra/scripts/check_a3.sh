set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
B=(/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P)
python3 -B "$S/gripcheck.py"
python3 -B "$S/strain.py" > "$D/strain.txt"
python3 -B "$S/detail.py" > "$D/sculpt.txt"
mv "$D/detailed.png" "$D/a3_detailed.png"
mv "$D/one_metre.png" "$D/a3_head.png"
python3 -B "$S/shoulder.py"
bash "$S/measure.sh"
"${B[@]}" "$S/corners.py"
python3 -B "$S/audit.py" > "$D/audit.txt"
bash "$S/gates.sh"
mkdir -p "$D/a3"
cp "$D"/*.txt "$D"/*.csv "$D/a3/"
sha256sum "$P"/export/*.glb > "$D/a3/SHA256SUMS"
