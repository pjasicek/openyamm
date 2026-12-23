#!/usr/bin/env bash
# full.sh: garments -> low -> rig -> clips -> film, gate, hole test, path, clay GLB, close-ups, gait gate
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); bash $P/scripts/chain.sh && bash $P/scripts/clips.sh Standing Attack Hit Walk Run Sprint Fidget Death; bash $P/scripts/look.sh; bash $P/scripts/gait.sh $P/work/clay.glb | sed -n '/1. stride/,$p'
