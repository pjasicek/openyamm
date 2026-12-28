#!/usr/bin/env bash
# Keep the measurements from the first pass, without another model or film folder.
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
run=$1
shift
mkdir -p "$D/$run"
for f in reduce.txt far_check.tsv far_contacts.tsv allframes.txt details.png paint.png eyes.tsv; do
    cp "$D/$f" "$D/$run/$f"
done
bash "$S/candidate.sh" "$@" pack
bash "$S/run.sh" far_check &
contact=$!
bash "$S/candidate.sh" allframes
wait "$contact"
bash "$S/run.sh" proof
