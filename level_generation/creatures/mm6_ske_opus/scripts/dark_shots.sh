#!/usr/bin/env bash
# dark_shots.sh [old n b]: installed / before (work/before_dark) / now (export) in a copy of the wave's viewer (work/dark/viewer; needs the web server on 8912; LOCAL=1; no TMPDIR: a long one breaks Chrome), same light and camera -> work/dark/shots/<v>/; dark_sheet.py puts them together
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; V=$P/work/dark/viewer; O=$P/work/dark/shots
python3 - $P <<'PY'
import json,sys
P=sys.argv[1]; t=open(P+'/../opus_wave/viewer/data_leadg.js').read(); head,rest=t.split('export const DATA = ',1); D=[d for d in json.loads(rest.strip().rstrip(';')) if d['id']=='mm6_ske']
for v,u in (('n','work/before_dark'),('b','export')):
    d=json.loads(json.dumps(D).replace('mm6_ske_opus/ready/','mm6_ske_opus/'+u+'/').replace('"../../../../','"/')); open(f'{P}/work/dark/viewer/data_{v}.js','w').write(head+'export const DATA = '+json.dumps(d)+';\n')
def S(m):
    r=[]
    for t in 'abc':
        r+=[['head_'+t,f"viewer.click('modes','{m}');viewer.setTime(0.3);viewer.click('tiers','ske_{t}');viewer.click('focus','head');viewer.click('views','front')"],['headq_'+t,"viewer.click('views','quarter')"],['body_'+t,"viewer.click('focus','body');viewer.click('views','front')"]]
    return r+[['back_a',"viewer.click('tiers','ske_a');viewer.click('views','back')"]]
for v,m in (('old','old'),('n','new'),('b','new')): json.dump({'mm6_ske':S(m)},open(f'{P}/work/dark/shots/{v}.json','w'))
PY
for v in ${@:-old n b}; do mkdir -p $O/$v; s=$v; [ $v = old ] && s=n; for t in 1 2 3; do SET=$s timeout 170 node $V/shots.mjs $O/$v mm6_ske 1600x950 $O/$v.json && break; done; done
