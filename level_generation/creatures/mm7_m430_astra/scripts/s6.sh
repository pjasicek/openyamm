set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
S="$P/scripts"
B="$P/review/stopB3"
C="$P/work/cand"
M=worlds/mm7/models
file=mm7_m430.glb
mkdir -p "$B"
python3 -B "$S/head6.py"
python3 -B "$S/proof6.py" > "$B/proof.txt"
python3 -B "$P/work/probes/check_glb.py" "$P/ready/$file" "$P/ready/mm7_m430_dagger_astra.glb" > "$B/check.txt"
WIGHT_FINAL=1 python3 -B "$S/head6_views.py"
WIGHT_FINAL=1 python3 -B "$S/side6.py" > "$B/colour.txt"
sha256sum "$P/ready/$file" "$P/ready/mm7_m430_dagger_astra.glb" "$P/ready/actors_rows.patch" > "$B/package.sha256"
cp "$B/package.sha256" "$P/ready/sha256.txt"
# Keep the existing private S5 actor rows and dagger. Cook only the changed Wight.
cmp "$P/ready/mm7_m430_dagger_astra.glb" "$C/source/$M/mm7_m430_dagger_astra.glb"
cp --remove-destination "$P/ready/$file" "$C/source/$M/$file"
python3 -B /home/pjasicek/github/OpenYAMM/tools/cook_models.py --profile desktop --source "$C/source" --output "$C/cooked" --only "$M/$file"
bash "$S/private_game.sh"
python3 -B "$S/ingame.py" "$P" head --world mm7 --ids 421,422,423
grep -q 'vsync=true' "$P/work/s6/game/game.log"
cp "$P/work/s6/game/01-day.png" "$B/day.png"
cmp "$P/ready/$file" "$C/source/$M/$file"
sha256sum -c "$B/package.sha256"
