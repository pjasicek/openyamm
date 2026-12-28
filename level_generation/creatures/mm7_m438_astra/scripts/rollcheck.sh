set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB2
python3 -uB "$S/export.py" --final
for k in 0 1 2 3; do M438_LOD=$k python3 -B "$S/coverage.py" --fall; done
/snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/see_through.py -- /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/export/mm7_m438.glb LOD0 Death Dead > "$D/fall_test.txt"
grep 'SEE Zombie .* holes 0$' "$D/fall_test.txt"
