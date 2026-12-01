#!/usr/bin/env bash
# Every heavy job of this project (Blender, mpqem, MeshLab) through the remake run's slot limiter (three heavy jobs at
# once across all agents) and tools/heavy.sh (memory cap CAP GB, default 8; the brief's cap for Blender/MeshLab jobs).
exec /home/pjasicek/github/OpenYAMM/output/xeen_model_remake/heavyslot.sh "${CAP:-8}" "$@"
