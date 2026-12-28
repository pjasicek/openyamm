set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/${M438_REVIEW:-stopB2}
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G="$P/export/mm7_m438.glb"
B=(/snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P)
(
  for k in 0 1 2 3; do M438_LOD=$k python3 -B "$S/show.py"; done
  python3 -B "$S/boards.py" > "$D/shape.txt"
  python3 -uB "$S/view.py"
  python3 -B "$S/attack.py"
  python3 -B "$S/axilla.py"
) > "$P/work/pictures.log" 2>&1 &
pictures=$!
bash "$S/coverage.sh" > "$P/work/visibility.log" 2>&1 &
visibility=$!
(
  "${B[@]}" "$C/opus_wave/see_through.py" -- "$G" LOD0 LOD1 > "$P/work/see_near.txt"
) &
near=$!
(
  "${B[@]}" "$C/opus_wave/see_through.py" -- "$G" LOD2 LOD3 > "$P/work/see_far.txt"
) &
far=$!
bash "$S/measure.sh" > "$P/work/measure.log"
python3 -B "$C/claude_shared/texture_quality.py" "$G" "$P/export/mm7_m438_forearm_astra.glb" --json "$D/texture_quality.json" > "$D/texture_quality.txt"
python3 -B "$S/gripcheck.py"
python3 -B "$S/audit.py" > "$D/audit.txt"
python3 -B "$S/strain.py" > "$D/strain.txt"
python3 -B "$S/landmarks.py" > "$D/landmarks.txt"
"${B[@]}" "$S/corners.py"
ALL_LEVELS=1 bash "$S/gates.sh"
wait "$visibility"
wait "$pictures"

wait "$near"
wait "$far"
cat "$P/work/see_near.txt" "$P/work/see_far.txt" > "$D/see_through.txt"
test "$(grep -c '^SEE Zombie.* holes 0$' "$D/see_through.txt")" -eq 4
python3 -B "$S/metrics.py" > "$D/metrics.txt"
python3 -B "$S/density.py" > "$D/density.txt"

python3 -B "$S/verify.py" > "$D/verified.txt"
sha256sum --check "$P/ready/sha256.txt"
