#!/usr/bin/env bash
# Lane L6: head-set promotion of the five wave-1 R families into export, one after the other (promote_one.sh).
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l6_head
bash $W/promote_one.sh servant 67189d5cb3c743fdbbd677aed32b466a a a a a a a servant a=xm1094
bash $W/promote_one.sh devotee 2b5b383759b74adc9942cbf2a99ecf87 a a a a a a devotee a=xm1019
bash $W/promote_one.sh prophet c8653e63de0a47fdbc5429ed100811ae a a a a a a - a=xm1021
bash $W/promote_one.sh recruit 76fda30d7d5c485abd574a6b70efa60c "a b c" a b c "a b c" abc recruit \
    a=xm1059 b=xm1058 c=xm1060
bash $W/promote_one.sh crossbowman bda5969569514413a3834b423d6eed3e "a b c" a b c "a b c" abc crossbowman \
    a=xm1004 b=xm1005 c=xm1006
echo "== all done $(date +%T)"
