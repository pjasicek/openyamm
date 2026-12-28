#!/bin/bash
set -euo pipefail
S="$2/scripts"
run() { bash "$S/run.sh" "$@"; }
run shape motion export
run round4 mesh trim space corners skull settled contract &
pid=$!
run detail heads plates bl:assemble bl:detail_blend
wait "$pid"
run palms sections sleeves measure &
pid=$!
run sh:gates
wait "$pid"
run sh:inspect
