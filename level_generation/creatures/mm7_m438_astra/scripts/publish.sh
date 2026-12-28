set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
D="$P/review/stopB2"
S="$P/scripts"
sha256sum --check "$D/frozen.sha256"
python3 -uB "$S/export.py" --final
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/check_glb.py "$P/export/mm7_m438.glb" "$P/export/mm7_m438_forearm_astra.glb"
mkdir -p "$P/ready"
cp "$P/export/mm7_m438.glb" "$P/export/mm7_m438_forearm_astra.glb" "$P/ready/"
bash "$S/candidate.sh" > "$D/game.txt" 2>&1
sha256sum "$P"/ready/*.glb "$P/ready/actors_rows.patch" > "$P/ready/sha256.txt"

python3 -B "$S/game_boards.py"
