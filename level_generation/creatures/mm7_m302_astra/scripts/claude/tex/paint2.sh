#!/usr/bin/env bash
# paint2.sh: second beard (first one had ropes instead of the modelled locks) and four more sets
T=$(dirname "$(realpath "$0")")/codex_repaint.sh
NOTE="A first try was rejected: it replaced the many narrow, flat, straight locks of the render by a dozen thick wavy ropes like dreadlocks. This time EVERY lock border of the render stays exactly where it is, about forty narrow locks in the front view; paint only fine single hairs INSIDE each lock, running along it, lying flat and smooth like combed coarse hair, with thin dark gaps where the render has them. No ropes, no twisting, no new waves. Before saving, blend your picture over the render at half opacity and check that the lock borders fall on each other; redo it if they do not." bash $T beard &
NOTE="The render shows no ribs on this part: add the same fine vertical knitted ribs as a ribbed jersey has, each about 9 pixels wide in the picture, straight from top to bottom, following the folds." bash $T shirt &
bash $T cap boots club & wait
