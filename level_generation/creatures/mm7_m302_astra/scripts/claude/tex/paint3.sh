#!/usr/bin/env bash
# paint3.sh: fleece again (the first one looked crocheted), vest and trousers
T=$(dirname "$(realpath "$0")")/codex_repaint.sh; X=$(dirname "$(realpath "$0")")/../../../work/tex/repaint
until [ -s $X/vest_right.png ] && [ $X/vest_right.png -nt $X/shirt_left.png ] && [ $X/trousers_right.png -nt $X/shirt_left.png ]; do sleep 5; done
NOTE="A first try was rejected: its small even knots looked like crochet or rope. Look at level_generation/creatures/mm7_m302_astra/references_repaint/claude/cuffs_front.png: it is the same fleece on his boots and is right. Paint the rolls with the same wool: irregular curls and locks of different size (15 to 45 pixels), each of single soft fibres, going in different directions, with clear dark gaps between them, creamy white." bash $T fleece &
bash $T vest trousers & wait
