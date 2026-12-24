#!/usr/bin/env bash
# clips.sh: joins clips.py and its parts (clips_*.py run in one name space) and runs them
D=$(dirname "$(realpath "$0")"); bash "$D/bl.sh" "py:clips.py"
