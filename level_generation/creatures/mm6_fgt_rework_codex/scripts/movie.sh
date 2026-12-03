#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work"
export TMPDIR="/proc/$$/cwd/tmp"
node ../scripts/head_bob_frames.mjs > frames.log
python3 ../scripts/head_bob_movie.py
