#!/usr/bin/env bash
# L6 head route: head layouts and AO of the five families, one after another (each Blender step through heavyslot).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in servant:67189d5cb3c743fdbbd677aed32b466a devotee:2b5b383759b74adc9942cbf2a99ecf87 \
            prophet:c8653e63de0a47fdbc5429ed100811ae recruit:76fda30d7d5c485abd574a6b70efa60c \
            crossbowman:bda5969569514413a3834b423d6eed3e; do
    f=${spec%%:*}; t=${spec##*:}
    echo "== $f $(date +%H:%M:%S)"
    bash $S/l6_head_layout.sh "$f" "$t" 2>&1 | tail -12
done
echo "== done $(date +%H:%M:%S)"
