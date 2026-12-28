set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
bash "$S/private_game.sh"
[[ -n "${NOCOOK:-}" ]] || bash "$S/candidate.sh"
for run in "$@"
do
    case "$run" in
        day|shadow|origday|astraday) flags="" ;;
        origfaces|astrafaces) flags="--face 103" ;;
        origtomb) flags="--spot dark --size .83" ;;
        hit) flags="--clip Hit" ;;
        death) flags="--clip Death" ;;
        jog) flags="--clip Jog" ;;
        shadowside) flags="--turn 90,180,270" ;;
        lat?) flags="--clip Attack --lod ${run#lat}" ;;
        lde?) flags="--clip Death --lod ${run#lde}" ;;
        ljo?) flags="--clip Jog --lod ${run#ljo}" ;;
        attack) flags="--clip Attack" ;;
        lip) flags="--face 103 --lod 2" ;;
        faces) flags="--face 103" ;;
        tomb) flags="--spot dark --size .83" ;;
        behind|origbehind) flags="--turn 180,180,180" ;;
        tombback|origtombback) flags="--spot dark --size .83 --turn 180,180,180" ;;
        side) flags="--turn 90,90,90" ;;
        hand) flags="--clip Attack" ;;
        sw?) flags="--lod ${run#sw} --turn 0,180,90" ;;
        swd?) flags="--lod ${run#swd} --turn 180,90,0 --spot dark --size .83" ;;
        lod?) flags="--lod ${run#lod}" ;;
        *) flags="--$run" ;;
    esac
    python3 "$S/ingame.py" "$P" "$run" --world mm6 --ids 577,578,579 --cand $flags
done
