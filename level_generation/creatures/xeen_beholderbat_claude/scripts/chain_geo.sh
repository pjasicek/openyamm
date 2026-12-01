#!/usr/bin/env bash
# Geometry -> UV -> dump -> compose -> clips (run under heavyslot.sh 16). Usage: TOK=<lease> scripts/chain_geo.sh
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$here"
scripts/step.sh build_model.py
scripts/step.sh uv.py
scripts/step.sh dump_uv3d.py
python3 scripts/compose.py
scripts/step.sh anim.py
