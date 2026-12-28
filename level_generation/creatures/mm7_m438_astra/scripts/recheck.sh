set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
B=(/snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P)
python3 -B "$S/export.py"
python3 -B "$S/shoulder.py"
python3 -B "$S/guides.py"
"${B[@]}" "$S/corners.py"
cat "$D/corner_overlap.txt"
if grep -Ev 'tests 0 overlaps' "$D/corner_overlap.txt"; then exit 1; fi
bash "$S/measure.sh" > "$P/work/measure.log" &
metrics=$!
python3 -B "$S/audit.py" > "$D/audit.txt"
python3 -B "$S/strain.py" > "$D/strain.txt"
bash "$S/gates.sh"
wait "$metrics"
mkdir -p "$D/a3"
cp "$D"/*.txt "$D"/*.csv "$D/a3/"
sha256sum "$P"/export/*.glb > "$D/a3/SHA256SUMS"
