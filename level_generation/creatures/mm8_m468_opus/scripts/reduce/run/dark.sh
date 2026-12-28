P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus
bash $P/scripts/candidate.sh $P/work/reduce/mm8_m468.glb || exit 1
for l in 0 1 2 3; do env LOCAL=1 bash $P/../opus_wave/wave_heavy.sh g 6 python3 -B $P/scripts/ingame.py $P dark_L$l --world mm6 --spot dark --ids 52,53,54 --cand --lod $l; done
echo dark done
