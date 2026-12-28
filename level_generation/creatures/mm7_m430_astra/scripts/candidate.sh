set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
R=/home/pjasicek/github/OpenYAMM
S="$P/scripts"
C="$P/work/cand"
M=worlds/mm7/models
mkdir -p "$C/source/$M" "$C/cooked/$M"
for file in mm7_m430 mm7_m430_dagger_astra; do
    cp --remove-destination "$P/ready/$file.glb" "$C/source/$M/$file.glb"
    python3 -B "$R/tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only "$M/$file.glb"
done
python3 -B "$S/bind.py"
bash "$S/private_game.sh"
function capture_wight {
    python3 -B "$S/ingame.py" "$P" "$1" --world mm7 --ids "${2:-421,422,423}" "${@:3}"
}
capture_wight shadow
capture_wight day
capture_wight dungeon_before
capture_wight dungeon
capture_wight look '' --look
capture_wight lod0 '' --lod 0
capture_wight lod1 '' --lod 1
capture_wight lod2 '' --lod 2
capture_wight lod3 '' --lod 3
capture_wight fight '' --fight
capture_wight dungeon_fight '' --fight
