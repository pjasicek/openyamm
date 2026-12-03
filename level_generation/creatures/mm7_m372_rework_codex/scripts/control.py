"""Put exact unsmoothed library keys on a fully skinned original MM9 female control, preserving its own inverse binds."""
from common import *
import hashlib,copy,shutil
lib=Glb(C/'mm9_peasantf1_claude/source/mm9_lib/pfemale.glb')
raw=Glb(C/'mm9_peasantf8_claude/source/mm9/pf8a.glb')
m=model(C/'mm9_peasantf1_claude/source/mm9_lib/pfemale.glb')
nodes={v['name']:i for i,v in enumerate(raw.j['nodes'])}
joints=lib.j['skins'][0]['joints'];assert set(lib.j['nodes'][i]['name'] for i in joints)<=nodes.keys()
for image in raw.j.get('images',[]):
    if 'uri' in image:
        rel=Path(image['uri']);dest=P/'work/control'/rel;dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(C/'mm9_peasantf8_claude/source/mm9'/rel,dest)
raw.j['animations']=[]
for clip,name in [('stand1','Standing'),('Walk','Walk'),('run','run')]:
    a=copy.deepcopy(lib.j['animations'][m.clips[clip]]);a['name']=name
    for ch in a['channels']:ch['target']['node']=nodes[lib.j['nodes'][ch['target']['node']]['name']]
    for s in a['samplers']:
        for k in ['input','output']:
            old=s[k];acc=lib.j['accessors'][old];s[k]=raw.add(lib.acc(old),acc['componentType'],acc['type'])
            if 'min' in acc:raw.j['accessors'][s[k]].update(min=acc['min'],max=acc['max'])
    raw.j['animations'].append(a)
raw.compact();out=P/'work/control/pfemale-raw.glb';raw.save(out)
# All inputs and outputs above reproduce the authentic animation tracks, with no amplitude or key-time changes.
a=model(out);g0=m.glb;g1=a.glb
for a0,a1 in zip([g0.json['animations'][m.clips[c]] for c in ('stand1','Walk','run')],g1.json['animations']):
    for s0,s1 in zip(a0['samplers'],a1['samplers']):
        for k in ('input','output'):assert np.array_equal(g0.accessor(s0[k]),g1.accessor(s1[k]))
sys.path.insert(0,str(C/'audit_mm678_20261111'));import motion_audit
audit=motion_audit.Audit(out);ref=json.loads((C/'audit_mm678_20261111/scores.json').read_text())['mm9_attack_reference']['biped']
r,_=audit.clip('Walk',30);keys=['amp_p90','body_share','peak_speed']
receipt=dict(mesh='MM9 original PEASANTF8a',animation='PEASANTFEMALE Walk',seconds=max(a.clip_times('Walk')),source_sha256=hashlib.sha256((R/'mm9/extracted/MODELS/MODELS/PEASANTFEMALE.abc').read_bytes()).hexdigest(),
            ratio=float(np.mean([r[k]/ref[k] for k in keys])),raw_keys_match=True,values={k:r[k] for k in keys},reference=ref)
(P/'review/gates/donor.json').write_text(json.dumps(receipt,indent=2));print(receipt)

import subprocess
preview=P/'work/control/pfemale-viewer.glb'
subprocess.run([sys.executable,str(C/'mm6_pfem_rebuild_claude/scripts/mirror_glb.py'),str(out),str(preview)],check=True)
v=Glb(preview);roots=v.j['scenes'][0]['nodes'];si=len(v.j['nodes'])
floor=a.lowest('Standing',0)
v.j['nodes'].append(dict(name='Viewer floor alignment',translation=[0,-floor,0],children=roots))
v.j['scenes'][0]['nodes']=[si];v.save(preview)
