#!/bin/bash
# body, face and detailed costume from scratch (all on the server): first.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus
set -e
$P/py body.py > $P/work/logs/body.log
$P/py face_from.py 2.0 > $P/work/logs/face_from.log
$P/py face_json.py
$P/py head.py | tail -1
$P/py base.py > $P/work/logs/base.log
$P/py suit.py
