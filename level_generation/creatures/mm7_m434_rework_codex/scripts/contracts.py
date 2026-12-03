"""Audit the candidate binaries and six saved binding rows without redirecting the installed audit tools."""
from pathlib import Path
import hashlib
import json
import sys
import yaml
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
C=P.parent/'claude_shared'
sys.path[:0]=[str(C/'floor'),str(C/'postprocess')]
from glb_pose import Glb,Model
import floor_audit,gait_audit

def posed(m,clip=None,time=0):
    return m.skinned_positions(m.world(m.sample(clip,time) if clip else {}))[0][0]

def mask(pos,tri,angle):
    a=np.deg2rad(angle)
    xy=np.stack([pos[:,0]*np.cos(a)-pos[:,2]*np.sin(a),pos[:,1]],axis=1)
    xy=xy*[360,-360]+[280,450]
    im=Image.new('1',(560,500))
    draw=ImageDraw.Draw(im)
    for face in xy[tri].astype(int):
        draw.polygon([tuple(pt) for pt in face],fill=1)
    return np.asarray(im)

report={}
for stem,world in [('mm7_m434','mm7'),('mm8_m560','mm8')]:
    source=P/f'work/before_rework/{stem}.glb'
    candidate=P/f'export/{stem}.glb'
    a,b=Glb(source),Glb(candidate)
    ma,mb=Model(a),Model(b)
    expected=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text())
    target_rows=yaml.safe_load((C.parents[2]/f'assets_dev/worlds/{world}/models/actors.yml').read_text())['actors']
    assert expected==[r for r in target_rows if r.get('model')==expected[0]['model']]
    assert a.json['materials']==b.json['materials'] and a.json['extensions']==b.json['extensions']
    assert a.json['textures']==b.json['textures'] and a.json['samplers']==b.json['samplers']
    assert all(np.all(np.diff(b.accessor(s['input'])[:,0])>0) for anim in b.json['animations'] for s in anim['samplers'])
    assert set(ma.clips)==set(mb.clips)
    assert np.allclose([ma.clip_times(k)[-1] for k in ma.clips],[mb.clip_times(k)[-1] for k in ma.clips])
    mbnames=[b.json['nodes'][i]['name'] for i in mb.joints]
    assert [a.json['nodes'][i]['name'] for i in ma.joints]==mbnames[:len(ma.joints)]
    assert {'Spine2','Neck5','Tail9'}.issubset(mbnames)
    assert all(r['skin'] in {v['name'] for v in b.json['extensions']['KHR_materials_variants']['variants']} for r in expected)
    for row in expected:
        assert row['animation']['sockets']=={} and row['animation']['upper_body_root']=='Spine2'
        assert set(row['clips'].values())==set(mb.clips)
        assert all(v['impact']==5/6 for v in row['animation']['events'].values())
    for i,(before,after) in enumerate(zip(a.json['meshes'],b.json['meshes'],strict=True)):
        assert before.get('extras')==after.get('extras')
        for x,y in zip(before['primitives'],after['primitives'],strict=True):
            assert x.get('extensions')==y.get('extensions') and x.get('material')==y.get('material')
            assert np.array_equal(a.accessor(x['indices']),b.accessor(y['indices']))
            for attr,idx in x['attributes'].items():
                if i>=2 or attr!='TEXCOORD_0':
                    assert np.array_equal(a.accessor(idx),b.accessor(y['attributes'][attr])),(stem,i,attr)
    assert np.max(abs(posed(ma)-posed(mb)))<2e-6
    errs={}
    for tag,k,end,other in [('loop','Fly',1,'Fly'),('corpse','Death',.75,'Dead'),
                           ('attack_recovery','Attack',1.125,'Fly'),('hit_recovery','Hit',.875,'Fly')]:
        errs[tag]=float(np.max(np.linalg.norm(posed(mb,k,end)-posed(mb,other),axis=1)))
        assert errs[tag]<1e-5,(tag,errs[tag])
    rows=[dict(r,model=str(candidate)) for r in expected]
    floor=floor_audit.audit(world,None,2.5,.01,rows)
    gait=gait_audit.audit(world,None,rows)
    assert len(floor)==len(gait)==3
    tri=ma.primitives[0]['triangles']
    angles=[0,45,90,135,180]
    bind_iou=[]
    for angle in angles:
        x=mask(posed(ma),tri,angle);y=mask(posed(mb),tri,angle)
        bind_iou.append(float((x&y).sum()/(x|y).sum()))
    assert min(bind_iou)>.999
    ratios=[]
    for angle in angles:
        areas=[sum(mask(posed(m,'Fly',t),tri,angle).sum() for t in np.arange(8)/8) for m in [ma,mb]]
        ratios.append(float(areas[1]/areas[0]))
    report[stem]=dict(sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
        source_binary_chunk_sha256=hashlib.sha256(a.bin).hexdigest(),
        candidate_binary_chunk_sha256=hashlib.sha256(b.bin).hexdigest(),joint_count=len(mb.joints),
        transition_max_distance=errs,floor=floor,gait=gait,bind_silhouette_iou=bind_iou,
        flight_cycle_projected_area_after_over_before=ratios,azimuth_degrees=angles)
assert len({r['candidate_binary_chunk_sha256'] for r in report.values()})==1
(P/'review/contracts.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({stem:[r['transition_max_distance'],r['flight_cycle_projected_area_after_over_before']] for stem,r in report.items()}))
assert not any(f['problems'] for r in report.values() for f in r['floor'])
assert not any(g['flagged'] for r in report.values() for g in r['gait'])

