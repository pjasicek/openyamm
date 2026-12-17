#!/bin/bash
# Lane M1 (2026-12-12): register every M1 head set's 01_front to its base features (m1_landmarks.py), then check.
#     m1_register_all.sh <fam> [<fam> ...]
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for fam in "$@"; do
    echo "=== $fam"
    python3 $S/m1_landmarks.py fix $fam all 2>&1 | grep -v "^/\|holes"
done
echo "=== check after"
python3 $S/m1_landmarks.py check "$@"
