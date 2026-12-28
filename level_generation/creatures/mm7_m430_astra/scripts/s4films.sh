set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB2
export WIGHT_FINAL=1
python3 -B "$S/s4boards.py" details turns &
a=$!
python3 -B "$S/s4boards.py" Attack Hit Standing Sprint Running &
b=$!
python3 -B "$S/s4boards.py" Death Fidget Walking Jog Dead &
c=$!
for g in mm7_m430 mm7_m430_dagger_astra; do
    python3 -B "$S/uv_audit.py" "/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/ready/$g.glb" "/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/ready/$g.glb" > "$B/uv_$g.txt"
done
wait "$a"
wait "$b"
wait "$c"
