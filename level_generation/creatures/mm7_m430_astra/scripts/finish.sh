set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
D="$P/work/probes"
B="$P/review/stopB"
G="$P/export/mm7_m430.glb"
K="$P/export/mm7_m430_dagger_astra.glb"
export PYTHONDONTWRITEBYTECODE=1
python3 "$S/tools.py"
python3 "$D/check_winding.py" "$G" "$K" > "$B/winding.txt"
python3 "$D/wax_probe.py" > "$B/wax.txt"
python3 "$D/arm_spin.py" "$G" > "$B/spin.txt"
python3 "$D/motion_energy.py" "$G" "$P/../../../assets_source/worlds/mm7/models/mm7_m430.glb" > "$B/motion.txt"
for probe in cloth_motion robe_wobble
do
    python3 "$D/$probe.py" "$G" Standing Walking Jog Sprint Running Fidget Attack Hit Death Dead > "$B/$probe.txt"
done
python3 "$S/measures.py" > "$B/measures.txt"
python3 "$S/sample2.py" > "$B/sample2.txt"
echo "Cloth and grip"
bash "$S/numbers.sh"
echo "Stride and motion"
