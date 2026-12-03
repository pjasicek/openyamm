"""Private desktop cook and registry, using only the verified model's cached texture receipts."""
import os,subprocess,shutil,yaml,json,hashlib
from common import *
sys.path.insert(0,str(SHARED/'postprocess'))
import stride_audit,gait_audit
stage=P/'work'; rel=Path('worlds/mm7/models');fname=OUT.name
source=stage/'cook_source';cook=stage/'cooked';root=stage/'runtime_root'
for d in [source/rel,cook/rel/'textures',source/'.cook-cache/models']:d.mkdir(parents=True,exist_ok=True)
original=yaml.safe_load((stage/'before_rework/actors_entries.yml').read_text())
live=ROOT/'assets_dev'
def replace(path,data):
    tmp=path.with_name(path.name+'.private-new')
    tmp.write_bytes(data);os.replace(tmp,path)
def hashpath(p): return hashlib.sha256(p.read_bytes()).hexdigest()
cachekey=str(rel/fname)
cachepath=source/'.cook-cache/models/desktop.json'
if not cachepath.exists():
    receipts=json.loads((ROOT/'assets_source/.cook-cache/models/desktop.json').read_text())
    base=receipts['model:'+cachekey]
    assert base['inputs']['source']==hashpath(BASE)
    selected={}
    for tex in base['textures']:
        path=rel/'textures'/(tex['key']+'.oytex')
        assert hashpath(live/path)==receipts[str(path)]['output']
        shutil.copyfile(live/path,cook/path);selected[str(path)]=receipts[str(path)]
    cachepath.write_text(json.dumps(selected))
replace(source/rel/fname,OUT.read_bytes())
subprocess.run([sys.executable,str(ROOT/'tools/cook_models.py'),'--source',str(source),'--output',str(cook),'--profile','desktop','--only',cachekey],check=True)
if not root.exists():
    tmp=stage/'preparing_mount'
    subprocess.run(['cp','-al',live,tmp],check=True);tmp.rename(root)
for file in [cook/rel/fname,*(cook/rel/'textures').glob('*.oytex')]:
    replace(root/file.relative_to(cook), file.read_bytes())
m=Model(Glb(OUT))
strides={}
for c,key in [('Walking','stride_length'),('Jog','run_stride_length')]:
    val,share=stride_audit.measure(m,c); feet=stride_audit.measure_feet(m,c)
    print(c,'stride',val,'feet',feet,'contact',share)
    strides[key]=round(val,4)
reg=rel/'actors.yml';whole=yaml.safe_load((live/reg).read_text())
mine={r['descriptor']:r for r in original}
assert [r for r in whole['actors'] if r['descriptor'] in mine]==original
import copy
rows=copy.deepcopy(original)
for r in rows:
    a=r['animation'];a.update(strides,upper_body_root='Bip01 Spine1')
    a['look']['nodes']=['Bip01 Neck','Bip01 Head']
    assert r['scale']==91.3 and r['clips']['attack_melee']==r['clips']['attack_ranged']=='Walking'
mapping={r['descriptor']:r for r in rows}
assert len(mapping)==9
whole['actors']=[mapping.get(r['descriptor'],r) for r in whole['actors']]
replace(root/reg,yaml.safe_dump(whole,sort_keys=False).encode())
(P/'integration/mm7_actors.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
for r in rows:r['model']=str(OUT)
rules={k:gait_audit.audit('mm7',None,rows,k) for k in ('standard','maw')}
(P/'review/gates/rulesets.json').write_text(json.dumps(rules,indent=2))
assert all(len(rr)==9 and not any(r['flagged'] for r in rr) for rr in rules.values())
