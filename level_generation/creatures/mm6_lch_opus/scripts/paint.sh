#!/usr/bin/env bash
# paint.sh : Codex paints the body sets (renders in work/repaint/ from repaint_views.py; skull and crown are painted already), then one sheet of all results
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; export TMPDIR=$P/work/tmp
for s in ${SETS:-neck armour legl arml strips sleevel sleever platesl bootl handl}; do bash $P/scripts/codex_repaint.sh $s & done; wait
O=$P/references_repaint; for s in ${SETS:-neck armour legl arml strips sleevel sleever platesl bootl handl}; do for v in front left back right; do echo $O/${s}_$v.png; done; done | xargs python3 $P/scripts/sheet.py $P/work/tmp/p_body.png 420 4; echo PAINTDONE
