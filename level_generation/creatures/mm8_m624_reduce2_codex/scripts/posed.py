"""Measure the two distinct trials using the installed GLB rig, indexed surfaces and six socket-local sword meshes."""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb, Model

src=Glb(p/'work/before_rework/mm8_m624.glb')
model=Model(src)
node={n['name']:i for i,n in enumerate(src.json['nodes'])}
tags=('before','r80','r20')
files=[src]+[Glb(p/f'work/{tag}.glb') for tag in tags[1:]]
def indices(g,mi=0):
    return g.accessor(g.json['meshes'][mi]['primitives'][0]['indices']).astype(int).reshape(-1,3)
tris={tag:indices(g) for tag,g in zip(tags,files)}
body,=model.primitives
pos,weight,joint=[body[k] for k in ('positions','weights','joints')]
# Deviations at retained vertices are exactly zero in both directions, including each UV corner.
keys=[(tuple(v),tuple(sorted((int(j),round(float(w),6)) for j,w in zip(js,ws) if w))) for v,js,ws in zip(pos,joint,weight)]
groups={}
topo=np.array([groups.setdefault(k,len(groups)) for k in keys])
drop={}
common={}
for tag in tags[1:]:
    retained=set(topo[tris[tag].ravel()])
    ids=np.array([i for i in np.unique(tris['before']) if topo[i] not in retained])
    _, ix=np.unique(topo[ids],return_index=True)
    drop[tag]=ids[ix]
    common[tag]=2*len(retained)
l0={tag:np.unique(t) for tag,t in tris.items()}
rig=json.loads((p.parent/'mm8_m624_claude/work/rig.json').read_text())
names=np.array([src.json['nodes'][i]['name'] for i in model.joints])
rest_world=model.world({})
arms={}
hand_edges={}
swords={}
for sd,data in rig['hands'].items():
    ownership=(np.char.startswith(names,sd+'_')[joint]*weight).sum(1)
    hand=(np.array([n.startswith(sd+'_') and (n.endswith('_Hand') or any(k in n for k in ('thumb','index','middle','ring','pinky'))) for n in names])[joint]*weight).max(1)>.1
    t=tris['before']
    edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    e=np.unique(np.sort(edges[hand[edges].all(1)],axis=1),axis=0)
    lengths=np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1)
    hand_edges[sd]=e[lengths>1e-5],lengths[lengths>1e-5]
    arms[sd]=ownership>.6
    g=Glb(p/f'review/viewer/swords/mm8_m624_{sd.lower()}.glb')
    v=g.accessor(g.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    t=indices(g)
    swords[sd]=v,t,t[(v[t,1]>.10).all(1)]
def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def subset(t):
    ids,inv=np.unique(t,return_inverse=True)
    return ids,inv.reshape(-1,3).tolist()
def part_tree(x,part):
    ids,t=part
    return BVHTree.FromPolygons(x[ids].tolist(),t,all_triangles=True)
parts={}
torso=(np.array([n in ('Pelvis','Spine','Chest','UpperChest') for n in names])[joint]*weight).sum(1)>.7
for tag in ('before','r20'):
    t=tris[tag]
    parts[tag]={'torso':subset(t[torso[t].all(1)])}
    for sd in arms:
        fore=(np.array([n.startswith(sd+'_') and not n.endswith(('_Shoulder','_UpperArm')) for n in names])[joint]*weight).sum(1)>.6
        parts[tag][sd]=subset(t[arms[sd][t].all(1)])
        parts[tag][sd+'_fore']=subset(t[fore[t].all(1)])
def angle(v,w):
    return float(np.degrees(np.arccos(np.clip(v@w/np.linalg.norm(v)/np.linalg.norm(w),-1,1))))
def y_up(v):
    return np.array([v[0],v[2],-v[1]])
report={}
errs={t:[] for t in tags[1:]}
worst={t:{} for t in tags[1:]}
nposes=0
for clip in model.clips:
    duration=model.clip_times(clip)[-1]
    rate=96 if clip=='Attack' else 48
    times=np.unique(np.append(np.arange(0,duration,1/rate),duration))
    record=dict(samples=len(times),min_body_floor_m=100,min_sword_floor_m=100,max_floor_delta_mm=0,
                max_wrist_deg=0,max_hand_edge_ratio=0,max_attack_hand_step_deg=0,intersections={})
    prev={}
    for time in times:
        w=model.world(model.sample(clip,time))
        (x,_),=model.skinned_positions(w)
        nposes+=1
        floor=float(x[l0['before'],1].min())
        record['min_body_floor_m']=min(record['min_body_floor_m'],floor)
        ws,blade={},{}
        for sd,(v,t,b) in swords.items():
            transform=w[node[sd+'_Sword']]
            wp=v@transform[:3,:3].T+transform[:3,3]
            record['min_sword_floor_m']=min(record['min_sword_floor_m'],float(wp[:,1].min()))
            ws[sd],blade[sd]=tree(wp,t),tree(wp,b)
            e,length=hand_edges[sd]
            record['max_hand_edge_ratio']=max(record['max_hand_edge_ratio'],float((np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)/length).max()))
            idx=node[sd+'_Hand']
            fwd=w[idx,:3,:3]@np.linalg.solve(rest_world[idx,:3,:3],y_up(rig['hands'][sd]['forward']))
            record['max_wrist_deg']=max(record['max_wrist_deg'],angle(fwd,w[idx,:3,3]-w[node[sd+'_Forearm'],:3,3]))
            if clip=='Attack' and sd in prev:
                delta=prev[sd].T@w[idx,:3,:3]
                step=float(np.degrees(np.arccos(np.clip((delta.trace()-1)/2,-1,1))))
                record['max_attack_hand_step_deg']=max(record['max_attack_hand_step_deg'],step)
            prev[sd]=w[idx,:3,:3]
        def hits(kind,n):
            if n:
                info=record['intersections'].setdefault(kind,dict(samples=0,max_pairs=0))
                info['samples']+=1
                info['max_pairs']=max(info['max_pairs'],n)
        for a,b in itertools.combinations(ws,2):
            hits('sword / sword',len(ws[a].overlap(ws[b])))
        for tag in tags:
            t=tris[tag]
            all_body=tree(x,t)
            if tag!='before':
                err=np.array([all_body.find_nearest(x[i])[3]*1000 for i in drop[tag]])
                errs[tag].append(err)
                if float(err.max())>worst[tag].get('mm',0):
                    worst[tag]=dict(mm=float(err.max()),clip=clip,t=float(time),vertex=int(drop[tag][err.argmax()]))
                record['max_floor_delta_mm']=max(record['max_floor_delta_mm'],abs(float(x[l0[tag],1].min())-floor)*1000)
            if tag=='r80':
                continue
            trees={name:part_tree(x,part) for name,part in parts[tag].items()}
            for sd in swords:
                hits(tag+' blade / body',len(blade[sd].overlap(all_body)))
                for other in ws:
                    if sd!=other:
                        hits(tag+' sword / foreign arm',len(ws[other].overlap(trees[sd])))
                hits(tag+' forearm or hand / torso',len(trees[sd+'_fore'].overlap(trees['torso'])))
            for a,b in itertools.combinations(swords,2):
                hits(f'{tag} {a} / {b} arm',len(trees[a].overlap(trees[b])))
    report[clip]=record
    print(clip,record,flush=True)
result=dict(poses=nposes,clips=report,deviation={})
for tag,rows in errs.items():
    err=np.asarray(rows)
    q=float(np.percentile(np.r_[err.ravel(),np.zeros(common[tag]*len(rows))],99))
    result['deviation'][tag]=dict(p99_mm=q,removed_vertex_p99_mm=float(np.percentile(err,99)),worst=worst[tag])
(p/'review/gates/posed.json').write_text(json.dumps(result,indent=2)+'\n')
