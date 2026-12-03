#!/usr/bin/env bash
set -eu
python3 scripts/fit.py
../claude_shared/gltf_venv/bin/python -W ignore scripts/clips_mm9.py work/fitted.glb work/06_clips.glb scripts/roles.json work/clips.json
python3 scripts/contact.py
