#!/bin/bash
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts; python3 $S/body.py | head -1 && python3 $S/cage.py && python3 $S/skin.py && python3 $S/sculpt.py
