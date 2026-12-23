#!/usr/bin/env bash
# Read-only renders without the project lock, so several can run beside a build: shot.sh <shot.py arguments>
exec timeout 100 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$(dirname "$(realpath "$0")")/shot.py" -- "$@" > /dev/null
