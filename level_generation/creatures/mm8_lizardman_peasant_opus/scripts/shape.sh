#!/usr/bin/env bash
# shape.sh: head and skin, then garments, low mesh, rig and the pictures of chain.sh, all on one machine
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); B=$P/scripts/bl.sh
{ [[ ${1:-} == nohead ]] || $B 6 head.py; } & { [[ ${2:-} == noskin ]] || $B 6 skin.py; } & wait
bash $P/scripts/chain.sh; bash $P/scripts/stop_a.sh
