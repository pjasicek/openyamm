set -eu
S="$(dirname "$0")"
A="$(dirname "$S")/review/stopB2"
G="$(dirname "$S")/ready/mm6_mer1.glb"
clips="Standing Walk2 Walking Jog Running Attack Fidget Hit Death Dead"
python3 "$S/stance.py"
export FINAL=1
python3 "$S/action.py"
python3 "$S/boards.py" compare $clips
python3 "$S/small_boards.py"
python3 "$S/energy.py" "$G" > "$A/energy.txt"
python3 "$S/arm_spin.py" "$G" > "$A/arm_spin.txt"
python3 "$S/robe_wobble.py" "$G" $clips > "$A/robe_wobble.txt"
python3 "$S/cloth_motion.py" "$G" > "$A/cloth_motion.txt"
for clip in $clips
do
    python3 "$S/arm_in_body.py" "$clip" 0.766667
done > "$A/arm_in_body.txt"
python3 "$S/digest.py" > "$A/numbers.md"
bash "$S/rays.sh"
