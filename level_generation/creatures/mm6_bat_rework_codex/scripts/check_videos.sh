#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work/tmp"
export TMPDIR="/proc/$$/cwd"
node "$p/scripts/shots.mjs" --video-page
python3 "$p/scripts/report.py"
