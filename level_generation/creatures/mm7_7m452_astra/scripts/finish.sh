#!/bin/bash
set -euo pipefail
export FINAL=1
run() { bash "$S/run.sh" "$@"; }
S=$2/scripts
run contract palms measure mesh space corners sections sleeves trim skull round4 stance cradle sealed &
pid=$!
run sh:gates &
metrics=$!
run sh:inspect
wait "$pid"
wait "$metrics"
