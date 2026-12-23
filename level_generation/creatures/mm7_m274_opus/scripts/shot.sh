#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/work/tmp
# Read-only renders without the project lock, so several can run beside a build: shot.sh <shot.py arguments>
exec "$(dirname "$(realpath "$0")")/../../opus_wave/heavy3.sh" 5 timeout 300 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$(dirname "$(realpath "$0")")/shot.py" -- "$@" > /dev/null
