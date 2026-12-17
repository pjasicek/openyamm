#!/bin/bash
# Run m2_conform.sh for several sets one after another.
# Args: "<fam>|<sub>|<set>|<title>" ...
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in "$@"; do
    IFS='|' read -r fam sub set title <<< "$spec"
    echo "######## $fam $sub $set"
    bash "$S/m2_conform.sh" "$fam" "$sub" "$set" "$title" 2>&1 | grep -v "semi-alpha\|hole pixels"
done
