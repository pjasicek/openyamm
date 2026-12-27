#!/usr/bin/env bash
# run.sh "step" ...: steps.sh through any.sh once the server sees the newest scripts; shots in the form  S:<blend name>:<picture name>:<shot arguments>
P=$(dirname "$(dirname "$(realpath "$0")")"); a=(); S=$P/scripts
for x in "$@"; do if [[ $x == S:* ]]; then IFS=: read -r _ b p r <<< "$x"; a+=("shot.py $P/work/$b.blend $P/review/$p.png $r"); else a+=("$x"); fi; done
m=$(cat "$S"/*.py "$S"/*.json "$S"/*.sh | md5sum | cut -c1-32); sleep 3; bash $S/any.sh bash $S/fresh.sh $m bash $S/steps.sh "${a[@]}"
