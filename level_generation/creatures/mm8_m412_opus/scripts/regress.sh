#!/usr/bin/env bash
R=/home/pjasicek/github/OpenYAMM; cd $R; L=$R/level_generation/creatures/mm8_m412_opus/work/logs; export SDL_AUDIODRIVER=dummy
(OPENYAMM_REGRESSION_FILTER=mm8_pirate_actor_models_keep_native_roles tools/heavy.sh 6 timeout 400 ./build/game/openyamm --world mm8 --headless-run-regression-suite actors > $L/reg_pirate.log 2>&1; echo "pirate exit $?") &
(tools/heavy.sh 6 timeout 400 ./build/game/openyamm --world mm8 --headless-validate-actor-models > $L/reg_models.log 2>&1; echo "models exit $?") & wait
grep -i "pirate\|passed\|failed" $L/reg_pirate.log | tail -5 | cut -c1-250; grep -i "m412\|error\|fail\|valid" $L/reg_models.log | tail -5 | cut -c1-250
