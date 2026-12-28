set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
D="$P/review/${M438_REVIEW:-stopB2}"
G="$P/export/mm7_m438.glb"
echo "Reading $G"
python3 -B "$C/opus_wave/check_glb.py" "$G" "$P/export/mm7_m438_forearm_astra.glb" > "$D/glb.txt"
python3 -B "$C/opus_wave/motion_trace/scan.py" "$G" > "$D/scan.txt"
python3 -B "$C/opus_wave/attack_review/energy.py" mm7_m438_astra mm7_m438.glb mm7_m438_forearm_astra.glb L 0.6 > "$D/attack_energy.txt"
python3 -B "$C/claude_shared/gait_gate.py" "$G" > "$D/bob.txt" || echo "bob $?"
python3 -B "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m438.glb --candidate "$G" --set stride_length=1.6091 --set run_stride_length=2.2022 --set sprint_stride_length=3.5625 > "$D/gait.txt" || echo "gait $?"
cat "$D/glb.txt" "$D/bob.txt" "$D/gait.txt"
