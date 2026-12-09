#!/usr/bin/env bash
set -eu
d=$(cd "$(dirname "$0")" && pwd); p=$(realpath "$d/../.."); w="$p/work/review1"
python3 "$p/scripts/stage.py" after > "$w/stage.log"
python3 "$d/mobile.py" > "$w/mobile.log"
python3 tools/cook_models.py --verify --dev "$p/work/cooked" --android "$w/android" --only 'worlds/mm6/models/mm6_hrp.glb' > "$w/cook-verify.log"
bash "$p/scripts/check_game.sh"
bash "$d/remaining.sh"
