#!/bin/bash
# Stage 1's rebuild.sh creates the neutral surface, reference data and clay renderer.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
py() { bash "$s/rebuild.sh" py "$@"; }
blender() { worker="$1" bash "$s/rebuild.sh" blender "${@:2}"; }
py performance
py candidate
blender rig
blender contact actual 1
py audit
blender surfaces
py plates
py evidence
bash "$s/looks.sh"
bash "$s/gates.sh"
py proof
