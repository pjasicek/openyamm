#!/bin/bash
# Rebuild the Arcane v3 sounds from the processed takes: mix, install, measure, review page (README.md, "Rebuild").
# Paid generation is separate: tools/run_elevenlabs.sh run/process level_generation/sounds/arcane_school_v3_20261209/jobs.yml
set -euo pipefail
HERE="$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")"
python3 -I "$HERE/mix.py"
python3 -I "$HERE/time_stop.py"
python3 -I "$HERE/install.py"
python3 -I "$HERE/moments.py"
python3 -I "$HERE/measure.py" > /dev/null
python3 -I "$HERE/survey_takes.py" > /dev/null
python3 -I "$HERE/review_page.py"
