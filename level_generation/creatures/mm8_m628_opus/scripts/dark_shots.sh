#!/usr/bin/env bash
# dark_shots.sh <old n x p ...>: the states of dark_view.py in the viewer, same light, camera and time -> work/dark/shots/<state>/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/work/dark/viewer; O=$P/work/dark/shots; mkdir -p $O
python3 - $O <<'PY'
import json, sys
def S(m):
    r = [['front', f"viewer.click('modes','{m}');viewer.setTime(0.3);viewer.click('focus','body');viewer.click('views','front')"], ['quarter', "viewer.click('views','quarter')"], ['back', "viewer.click('views','back')"], ['side', "viewer.click('views','side')"], ['head', "viewer.click('focus','head');viewer.click('views','front')"], ['headq', "viewer.click('views','quarter')"], ['heads', "viewer.click('views','side')"], ['feet', "viewer.click('focus','feet');viewer.click('views','front')"]]
    for t in 'bc': r += [['front_' + t, f"viewer.click('tiers','m628_{t}');viewer.click('focus','body');viewer.click('views','front')"], ['head_' + t, "viewer.click('focus','head');viewer.click('views','front')"]]
    return r
for v in ('old', 'n', 'x', 'p'): json.dump({'mm8_m628': S('old' if v == 'old' else 'new')}, open(f'{sys.argv[1]}/{v}.json', 'w'))
PY
for v in "$@"; do mkdir -p $O/$v; s=$v; [ $v = old ] && s=n; (for t in 1 2 3; do SET=$s timeout 160 node $V/shots.mjs $O/$v mm8_m628 1600x950 $O/$v.json && break; done) & done; wait
