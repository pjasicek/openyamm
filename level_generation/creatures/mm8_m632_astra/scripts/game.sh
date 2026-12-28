#!/bin/bash
set -euo pipefail
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
r=/home/pjasicek/github/OpenYAMM
c=$p/work/cand
m=worlds/mm8/models
export TMPDIR="$p/work/tmp"
export PYTHONDONTWRITEBYTECODE=1
if [[ -z "${LANE_E:-}" ]]; then exec bash "$p/../opus_wave/lane_e.sh" local 6 bash "$p/scripts/game.sh" "$@"; fi
bash "$p/scripts/private_game.sh"
tour(){
    python3 "$p/scripts/ingame.py" "$p" "$1" --world mm8 --ids 175,176,177 "${@:2}"
}
for q in "$@";do
    case "$q" in
        cook)
            mkdir -p "$c/source/$m" "$c/cooked/$m"
            python3 "$p/scripts/rows.py"
            for f in mm8_m632 mm8_m632_crossbow_astra;do
                cp --remove-destination "$p/work/ready_b3/$f.glb" "$c/source/$m/$f.glb"
                python3 "$r/tools/cook_models.py" --profile desktop --source "$c/source" --output "$c/cooked" --only "$m/$f.glb"
            done ;;
        group|shadow) tour "$q" --cand ;;
        dungeon|shade) tour "$q" --spot "$q" --cand ;;
        olddungeon|oldshade) tour "$q" --spot "${q:3}" ;;
        shade1|dungeon1) tour "$q" --spot "${q%1}" --lod 1 --cand ;;
        far1|far2|far3) tour "$q" --cand --lod "${q:3}" ;;
        old2|old3) tour "$q" --lod "${q:3}" ;;
        bar) python3 "$p/scripts/ingame.py" "$p" bar --world mm7 --ids 403,404,405 --size 1.21 ;;
        fight) tour fight --cand --fight ;;
        fidget) tour fidget --cand --clip Fidget ;;
        walk) tour walk --cand --clip Walk2 ;;
        oldwalk) tour oldwalk --clip Walk2 ;;
        old) tour old ;;
        sprite) tour sprite --sprite ;;
        spriteshade|spritedungeon) tour "$q" --spot "${q:6}" --sprite ;;
        oldfight) tour oldfight --fight ;;
        *) exit 2 ;;
    esac
done
