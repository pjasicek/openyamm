#!/usr/bin/env bash
set -eu
sha256sum -c review/gates/dense-source.sha256
scripts/runtime.sh
python3 scripts/game.py before out
python3 scripts/game.py candidate in
python3 scripts/game.py candidate out
python3 scripts/distance.py
python3 scripts/trace.py
