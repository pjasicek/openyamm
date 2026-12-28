#!/bin/bash
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts; [ "$1" = all ] && bash $S/s3.sh; [ "$1" = skin ] && python3 $S/sculpt.py; python3 $S/parts.py && python3 $S/pic.py high body head hand foot back
