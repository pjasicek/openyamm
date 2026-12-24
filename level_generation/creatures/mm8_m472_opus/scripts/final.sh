#!/bin/bash
# full.sh, the shared checks and all review pictures, in this order
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus
bash $P/scripts/full.sh > $P/work/logs/full.txt 2>&1; sleep 15
bash $P/scripts/checks.sh > $P/work/logs/checks.txt 2>&1
bash $P/scripts/review.sh > $P/work/logs/review.txt 2>&1; echo done
