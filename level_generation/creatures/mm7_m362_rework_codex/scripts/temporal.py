"""Use the approved pilot's cyclic temporal measurements on this civilian and its speed controls."""
import importlib.util
import json
from common import *
spec=importlib.util.spec_from_file_location('pilot_gait',P.parent/'mm7_m352_rework_codex/scripts/19_walk_audit.py')
pilot=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
res={}
for k,path in [('old',BASE),('donor',DONOR),('candidate',OUT),('cook',P/'work/cooked/worlds/mm7/models/mm7_m362.glb')]:
    res[k]={}
    for c in ('Walking','Jog'):
        source={'Walking':'walk3','Jog':'run'}[c] if k=='donor' else c
        res[k][c]=pilot.measure(path,source)
        if k in ('candidate','cook'):
            assert not res[k][c]['raw_sign_changes']
for c in ('Walking','Jog'):
    assert res['candidate'][c]['joints']==res['cook'][c]['joints']
(P/'review/motion/temporal.json').write_text(json.dumps(res,indent=2))
