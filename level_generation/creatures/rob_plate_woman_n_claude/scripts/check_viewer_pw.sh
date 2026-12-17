#!/usr/bin/env bash
# check_viewer.mjs on the review viewer, one run per tier of <tag> (the viewer is served on 127.0.0.1:8912 by the
# shared review server; it is not started here). Usage: scripts/check_viewer_pw.sh <tag>
R=/home/pjasicek/github/OpenYAMM
tag="$1"
for t in a b c; do
  url="http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_${t}_$tag"
  node $R/level_generation/creatures/claude_shared/check_viewer.mjs "$url" 90 2>&1 | tail -3
  echo "CHECKVIEWER $t exit ${PIPESTATUS[0]}"
done
