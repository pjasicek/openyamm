set -eu
P="$(dirname "$(dirname "$0")")"
D="$P/work/probes"
B="$P/review/stopB"
G="$P/export/mm7_m430.glb"
K="$P/export/mm7_m430_dagger_astra.glb"
export PYTHONDONTWRITEBYTECODE=1
python3 "$D/check_glb.py" "$G" "$K" > "$B/check.txt"
python3 "$D/energy.py" mm7_m430_astra mm7_m430.glb mm7_m430_dagger_astra.glb R .60 Attack Dagger > "$B/energy.txt"
python3 "$D/arm_in_body.py" Attack .60 > "$B/arm.txt"
for clip in Standing Walking Jog Sprint Running Fidget Hit Death Dead
do
    python3 "$D/arm_in_body.py" "$clip" -1
done > "$B/arm_other.txt"
python3 "$D/scan.py" "$G" > "$B/scan.txt"
python3 "$D/gait_gate.py" "$G" > "$B/sway.txt" || cat "$B/sway.txt"
python3 "$D/stride.py" --world mm7 --model mm7_m430.glb --candidate "$G" > "$B/stride.txt" || tail -16 "$B/stride.txt"
python3 "$D/stride.py" --world mm7 --model mm7_m430.glb --candidate "$G" --set run=Running --set run_stride_length=2.399 > "$B/spare.txt" || tail -16 "$B/spare.txt"
