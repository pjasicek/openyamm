#!/usr/bin/env bash
# bl.sh "<script.py args>" ...: this project's Blender steps ("py:script.py" = venv python) one after another, as one heavy job of lead g.
D=$(dirname "$(realpath "$0")"); exec "$D/../../opus_wave/wave_heavy.sh" g "${CAP:-6}" bash "$D/chain.sh" "$@"
