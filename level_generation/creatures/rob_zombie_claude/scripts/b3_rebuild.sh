#!/usr/bin/env bash
# rob_zombie T2R (lane B3): rebuild after a region change: head rules and masks, body build, candidate (LOD, viewer,
# shots, gates). Run with the B3 lease after the previous build has finished.
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_zombie_claude
python3 "$P/scripts/b3_head_rules.py"
for t in a b; do python3 "$S/l6_head_regions.py" zombie "$t" | tail -2; done
python3 "$S/l6_finalize_head.py" zombie a b | tail -1
B3_REGIONS="scripts/b3_regions_a.json scripts/b3_regions_b.json" bash "$S/b3_build.sh" zombie "a b" a b b a b b 2>&1 | grep -v "^GUTTER" | tail -4
bash "$S/b3_candidate.sh" zombie
