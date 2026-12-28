# run_all.sh SGM [clips]: S body and sculpt, G garments, M game mesh and rig; then all (or the named) clips, export, gates, boards. Through opus_wave/wave_heavy.sh g 8.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus
bash $P/scripts/run_build.sh "$@" > $P/work/logs/full.txt 2>&1
bash $P/scripts/run_boards.sh > $P/work/logs/r18.txt 2>&1
bash $P/scripts/run_extra.sh
