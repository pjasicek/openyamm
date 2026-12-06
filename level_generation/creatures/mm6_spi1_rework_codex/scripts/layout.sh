#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
py=../claude_shared/sparrow_venv/py/bin/python
"$py" scripts/atlas_layout.py
"$py" ../claude_shared/sparrow_pack.py work/layout.npz work/packed.npz --rotation 90 --sep 8 --fill .63 --seconds 12 --runs 4
bash scripts/gates.sh
bash scripts/finish.sh
