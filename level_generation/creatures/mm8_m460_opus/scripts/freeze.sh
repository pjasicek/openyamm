#!/usr/bin/env bash
# freeze.sh go: ONLY after the seven points of the review of STOP A2 are done. Fixes shape, weights and clips for the UVs: work/frozen/{rig,low,clips}.npz, low.blend, high.blend. Refuses to run a second time.
P=$(dirname "$(dirname "$(realpath "$0")")"); F=$P/work/frozen; [[ $1 == go ]] || { echo "freeze.sh go, after the lead's word"; exit 2; }; [[ -e $F/rig.npz ]] && { echo "already frozen"; exit 3; }
mkdir -p $F $P/work/repaint $P/references_repaint; cp $P/work/rig.npz $P/work/low.npz $P/work/clips.npz $P/work/staff.npz $F/; cp $P/work/game.blend $F/low.blend; cp $P/work/view.blend $F/high.blend; ls -la $F
