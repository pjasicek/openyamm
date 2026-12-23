#!/usr/bin/env bash
# paint_queue.sh <set...>: waits (at most 60 minutes) for the pictures of each set (and for face_front.png in the case of the hands), then has it painted; all sets at once, codex_slot.sh limits them
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus
for s in "$@"; do ( for i in {1..360}; do grep -q "^SET $s " $P/work/logs/views.log && { [[ $s != hand? ]] || [[ -f $P/references_repaint/face_front.png ]]; } && break; sleep 10; done; bash $P/scripts/codex_repaint.sh $s; echo "PAINTED $s -> $?: $(ls $P/references_repaint | grep -c "^${s}_")" ) & done; wait
