#!/bin/bash
# grade.sh: compose, ramps, export of body and billhook (after a change of tune.json)
K=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/claude/tex; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; $PY $K/compose.py && $PY $K/ramps.py && $PY $K/export.py && $PY $K/export.py bill; echo graded
