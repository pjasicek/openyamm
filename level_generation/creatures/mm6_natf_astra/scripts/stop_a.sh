# Everything STOP A and A2 show, from the frozen export/: gates, films, boards. stop_a.sh gates | films | sculpt
set -eu
S="$(dirname "$(realpath "$0")")"
O="$S/../review/claude/stop_a3"; F="$S/../work/film"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
case "$1" in
gates) sha256sum "$S"/../export/*.glb > "$S/../review/claude/gates/sha256.txt"; bash "$S/gates_a.sh"; python3 "$S/limbs.py" > "$S/../review/claude/gates/limbs.txt"; python3 "$S/holes_part.py" "$S/../export/mm6_natf.glb" 1 > "$S/../review/claude/gates/holes_all_frames.txt"
  python3 "$S/face_free.py" "$S/../export/mm6_natf.glb" Attack Hit > "$S/../review/claude/gates/face_free.txt"; python3 "$S/bare.py" > "$S/../review/claude/gates/bare_skin.txt" ;;
films) python3 "$S/claude_film.py" export Attack "$F/now_attack"
  for c in Standing Fidget; do python3 "$S/claude_film.py" export $c "$F/now_$c" 4 front left right; done
  for c in Walk2 Jog Sprint Hit; do python3 "$S/claude_film.py" export $c "$F/now_$c" 1 front left right; done
  python3 "$S/claude_film.py" export Cast "$F/now_Cast" 2 front left right
  python3 "$S/claude_film.py" export Death "$F/now_Death" 2 wide wider
  python3 "$S/film_jpg.py" "$F" "$O" ;;
sculpt) python3 "$S/detail.py"; python3 "$S/stop_a_boards.py" "$O"; python3 "$S/stop_a2_boards.py" "$O" ;;
esac
