set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
S="$P/scripts"
D="$P/review/stopB3"
export M438_REVIEW=stopB3
sha256sum --check "$P/review/stopB2/frozen.sha256"
python3 -B "/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/check_glb.py" "$P/export/mm7_m438.glb" "$P/export/mm7_m438_forearm_astra.glb"
for model in mm7_m438.glb mm7_m438_forearm_astra.glb; do
    grep -F "$model B2 " "$D/changes.txt" | grep -F "B3 $(sha256sum "$P/export/$model" | cut -d' ' -f1)"
done
test "$(grep -c 'protected texels checked on GLB .*differences 0' "$D/colour.txt")" -eq 3
cp "$P/export/mm7_m438.glb" "$P/export/mm7_m438_forearm_astra.glb" "$P/ready/"
sha256sum "$P/ready/mm7_m438.glb" "$P/ready/mm7_m438_forearm_astra.glb" "$P/ready/actors_rows.patch" > "$P/ready/sha256.txt"
bash "$S/candidate.sh" > "$D/game.txt" 2>&1
python3 -B "$S/game_boards.py" > "$D/game_colour.txt"
bash "$S/readback.sh"
