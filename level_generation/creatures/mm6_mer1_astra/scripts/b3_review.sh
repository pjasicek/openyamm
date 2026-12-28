set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
A="$P/review/stopB3"
export FINAL=1
python3 "$S/game_boards.py"
python3 "$S/b3_colour.py"
python3 "$S/b3_check.py" > "$A/proof.txt"
python3 "$S/small_boards.py"
sha256sum "$P/ready/"*.glb "$P/ready/actors_rows.patch" "$A/"*.jpg "$A/"*.png "$A/game/"*/*.png "$A"/{colour.md,glb.txt,proof.txt,mouth.txt} > "$A/sha256.txt"
sha256sum --quiet --check "$A/sha256.txt"
