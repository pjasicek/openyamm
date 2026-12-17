#!/usr/bin/env bash
# Viewer shots for one tier into review/shots_<tier>/ . Usage: scripts/shots.sh <tier id> [shot ...]
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
t="$1"; shift
if [[ $# -eq 0 ]]; then
  set -- st_q:Standing:0:quarter:body st_f:Standing:0:front:body st_l:Standing:0:left:body st_b:Standing:0:back:body \
    walk_l:Walking:0.3:left:body walk_q:Walking:0.8:quarter:body att_l:AttackMelee:0.3:left:body att_q:AttackMelee:0.4:quarter:body att_f:AttackMelee:0.4:front:body \
    att_w:AttackMelee:0.25:quarter:body att2_q:AttackMelee2:0.4:quarter:body hit_q:Hit:0.3:quarter:body die_q:Death:0.35:quarter:body \
    die_l:Death:0.6:left:body dead_q:Dead:0.5:quarter:body \
    head_f:Standing:0:front:head head_q:Standing:0:quarter:head head_l:Standing:0:left:head feet_q:Standing:0:quarter:feet arms_q:Standing:0:quarter:arms
fi
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" --tier "$t" shots "$@" 2>&1 | tail -3
mkdir -p "$here/review/old_shots"
[[ -d "$here/review/shots_$t" ]] && mv "$here/review/shots_$t" "$here/review/old_shots/shots_${t}_$(date +%H%M%S)"
mv "$here/review/shots" "$here/review/shots_$t"
ls "$here/review/shots_$t" | head -30
