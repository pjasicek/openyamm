set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB2
grep -q "samples 414" "$B/measures.txt"
bash "$S/candidate.sh"
python3 -B "$S/ingame.py" /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra reference --world mm7 --ids 403,421,422
python3 -B "$S/ingame.py" /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra reference_c --world mm7 --ids 403,423,421
bash "$S/review4.sh"
sha256sum /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/ready/*.glb /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/ready/actors_rows.patch > "$B/package.sha256"
