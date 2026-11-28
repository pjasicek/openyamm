#!/usr/bin/env bash
# Every heavy job of this project through the repo's memory guard (AGENTS.md: a Blender bake is tools/heavy.sh 16).
exec /home/pjasicek/github/OpenYAMM/tools/heavy.sh "${CAP_GB:-16}" "$@"
