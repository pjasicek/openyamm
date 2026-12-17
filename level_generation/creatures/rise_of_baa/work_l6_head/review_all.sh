#!/usr/bin/env bash
# Head review builds of the five families from the real head paints (compose with the face skin reference, regions
# with the head allowlists and the body skin area, build into work/head_review/, viewer, shots), one at a time.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in "servant|a|a|a|a|a" "devotee|a|a|a|a|a" "prophet|a|a|a|a|a" "recruit|a b c|a|b|c|a b c" \
            "crossbowman|a b c|a|b|c|a b c"; do
    IFS='|' read -r f paints pa pb pc ht <<< "$spec"
    echo "== $f $(date +%T)"
    L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh "$f" "$paints" "$pa" "$pb" "$pc" "$ht" 2>&1 \
        | grep -E "^SEAM|share_of_head|untouched|changed|check_viewer|failed|SHEET|Error|Traceback|^[0-9a-f]{64}" \
        | cut -c1-700
done
echo "== done $(date +%T)"
