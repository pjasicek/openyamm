#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
python3 "$p/scripts/flight_phase.py"
python3 "$p/scripts/switches.py"
python3 "$p/scripts/report.py"
