#!/usr/bin/env bash
# paint8.sh: STOP B2: the sets whose shape changed, painted anew; the accepted pictures of the others stay (cuffs, shirt, trousers, bracers, belt, nape, club)
T=$(dirname "$(realpath "$0")"); P=$(realpath $T/../../..); K=$P/references_repaint/claude/rejected/stop_b; mkdir -p $K $P/work/tex/tmp
SETS=${*:-face beard cap vest fleece sleeves hands boots}
for s in $SETS; do for v in front left back right; do f=$P/references_repaint/claude/${s}_$v.png; [ ! -f $f ] || [ -f $K/${s}_$v.png ] || cp $f $K/; done; done
NOTE="The files of this set that already exist next to the brief belong to an older shape: do not look at them, overwrite them." bash $T/codex_repaint.sh $SETS
