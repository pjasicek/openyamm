set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
bash "$S/private_game.sh"
for level in 1 2 3
do
    python3 "$S/ingame.py" "$P" "installed$level" --world mm6 --ids 577,578,579 --lod "$level"
done
