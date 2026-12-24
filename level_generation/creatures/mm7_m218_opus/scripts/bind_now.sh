#!/usr/bin/env bash
# bind_now.sh: under shared.sh only: fresh actors.yml -> bind.py -> check -> rename. The state read is kept as work/actors_at_bind.yml
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m218_opus; Y=$R/assets_dev/worlds/mm7/models/actors.yml
cp "$Y" "$P/work/actors_at_bind.yml"; python3 -B "$P/scripts/bind.py" "$P/work/actors_at_bind.yml" "$Y.tmpB"; python3 -B "$P/scripts/rows_check.py" "$P/work/actors_at_bind.yml" "$Y.tmpB"
cmp "$P/work/actors_at_bind.yml" "$Y"; chmod --reference="$Y" "$Y.tmpB"; mv -f "$Y.tmpB" "$Y"
