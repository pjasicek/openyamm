#!/usr/bin/env bash
# T -> R phase, lane B1: a family from its downloaded Meshy jobs to the candidate review, once its head AO exists:
# the T version's before shots (t2r_before_shots.py, needs the project lock free: run after the head AO), then
# t2r_b1_after_head.sh (head paints per tier, candidate). The body paints (t2r_b1_paint.sh per tier) must be done.
# Usage: t2r_b1_family_run.sh <family> "<tiers>" <head job version> <candidate label> <build args...>
set -uo pipefail
f=$1
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
for i in $(seq 1 720); do [ -f "$P/textures/tp_head_ao_1k.png" ] && break; sleep 15; done
for i in $(seq 1 40); do
    pgrep -f "creature_workspace.py run --project $P " > /dev/null || break
    sleep 15
done
echo "== before shots $(date +%H:%M:%S)"
python3 "$S/t2r_before_shots.py" "$f" 2>&1 | grep -E "exit|sheet|running|Error|Traceback"
bash "$S/t2r_b1_after_head.sh" "$@"
