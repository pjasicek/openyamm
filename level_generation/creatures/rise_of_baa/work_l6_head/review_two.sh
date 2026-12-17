#!/usr/bin/env bash
# Head review rebuilds of the devotee and recruit after the skin-ramp fixes (compose, regions, build, viewer, shots).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in "recruit|a b c|a|b|c|a b c" "devotee|a|a|a|a|a"; do
    IFS='|' read -r f paints pa pb pc ht <<< "$spec"
    echo "== $f $(date +%T)"
    L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh "$f" "$paints" "$pa" "$pb" "$pc" "$ht" 2>&1 \
        | grep -E "^SEAM|share_of_head|untouched|changed|check_viewer|failed|SHEET|Error|Traceback|^[0-9a-f]{64}" \
        | cut -c1-900
done
echo "== done $(date +%T)"
