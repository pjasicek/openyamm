#!/bin/bash
set -eu
python3 scripts/fit_eye.py > review/logs/fit.log
bash scripts/audits.sh after
python3 - <<'PY'
import json
d=json.load(open('review/after/mm6_bh.json'))['clips']
for k,v in d.items():
    excess=max(x['bad_pct']-d['Standing']['deform'].get(r,{}).get('bad_pct',0) for r,x in v['deform'].items())
    print(k,excess)
    assert excess<=12,(k,excess)
a=d['Attack']
assert (a['amp_p90']/.3523+a['body_share']/.985+a['peak_speed']/5.27)/3>=.90
PY
python3 scripts/overlay.py > review/logs/overlay.log
python3 scripts/contracts.py > review/logs/contracts.log
