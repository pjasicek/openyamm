set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
S=$P/scripts
B=$P/review/stopB
python3 "$S/export.py"
python3 "$S/a4.py" > "$B/bend4.txt" &
pic=$!
python3 "$P/work/probes/check_glb.py" "$P/export/mm7_m430.glb" "$P/export/mm7_m430_dagger_astra.glb" > "$B/check4.txt"
python3 "$S/roots.py" > "$B/roots4.txt"
python3 "$S/contacts.py" > "$B/contacts4.txt"
wait "$pic"

bash "$S/detailed.sh"
