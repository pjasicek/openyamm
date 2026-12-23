#!/usr/bin/env bash
# all.sh "parts": round.sh, then the motion pipeline and its numbers
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus
bash $P/scripts/round.sh "$1" | grep -E "rror|RIG|LOW|File|unfold|beneath" | cut -c1-200; bash $P/scripts/close.sh
bash $P/scripts/motion.sh > $P/work/logs/_motion.txt 2>&1; grep -E "lift off.*to ([2-9]|[1-9][0-9])" $P/work/logs/clips.log; grep -E "rays|SEE|in body|under the floor|contact|^== .* -> 1$|rror" $P/work/logs/_motion.txt | cut -c1-260; bash $P/scripts/gait.sh | tail -6
