set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
R=/home/pjasicek/github/OpenYAMM
S="$P/scripts"
C="$P/work/cand"
M=worlds/mm7/models
mkdir -p "$C/source/$M" "$C/cooked/$M"
for file in mm7_m438 mm7_m438_forearm_astra; do
    cp --remove-destination "$P/ready/$file.glb" "$C/source/$M/$file.glb"
    python3 -B "$R/tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only "$M/$file.glb"
done
python3 -B "$S/bind.py"
bash "$S/private_game.sh"
function capture_zombie {
    python3 -B "$S/ingame.py" "$P" "$1" --review "${M438_REVIEW:-stopB2}" --world mm7 --ids "${2:-427,428,429}" "${@:3}"
}
capture_zombie day
if [[ "${M438_REVIEW:-stopB2}" == stopB3 ]]; then
    capture_zombie dungeon
    exit 0
fi
capture_zombie dungeon_before
capture_zombie dungeon
capture_zombie reference 403,427,429
capture_zombie look '' --look
capture_zombie lod0 '' --lod 0
capture_zombie lod1 '' --lod 1
capture_zombie lod2 '' --lod 2
capture_zombie lod3 '' --lod 3
capture_zombie fight '' --fight
