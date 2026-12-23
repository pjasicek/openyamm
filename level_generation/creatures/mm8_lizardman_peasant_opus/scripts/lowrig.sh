#!/usr/bin/env bash
# lowrig.sh: low mesh, rig, close pictures
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); B=$P/scripts/bl.sh
{ $B 6 low.py && $B 6 rig.py; } | grep -E "LOW|RIG|Error|line|unfold|digit"; bash $P/scripts/stop_a.sh | grep -vE "server_bl|^== shot"
