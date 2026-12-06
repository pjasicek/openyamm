"""Bound each dense held-pose distance by its actual skinned displacement from an exactly queried rigid-sword frame."""
from pathlib import Path
import numpy as np,sys,json
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
cfg=json.loads((p/'gates.json').read_text());swords=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
rig=gg.Glb(p/'export/mm8_m404.glb');meshes=gg.load_meshes(rig);result={}
for mi,m in enumerate(meshes):
    s=swords[mi%4];solid=gg.Surface(s,np.ones(len(s.rest),bool)).build(s.rest)
    assert solid.closed
    shaft=gg.Surface(s,s.select(cfg['props'][0]['hands'][0]['surface'])).build(s.rest)
    for side in 'LR':
        m.regions['hand_'+side]=m.select({'weights':[f'B_{side}_Hand*',f'B_{side}_Finger*'],'weight_min':.3})
        tri,b,groups,_=gg.grip_points(m,side,cfg);vi,ix=np.unique(tri,return_inverse=True);ix=ix.reshape(-1,3)
        bindpos=np.einsum('vkij,vj->vki',m.bind[m.joints[vi]],np.c_[m.vertices[vi],np.ones(len(vi))])*m.weights[vi,:,None]
        # Weld identical barycentric combinations across true joint/UV seams.
        terms=np.where(b[None,:,:]>0,(m.weld[tri][:,None,:]+1)*8+np.rint(b[None,:,:]*6).astype(int),0)
        _,ii,inv=np.unique(np.sort(terms,axis=2).reshape(-1,3),axis=0,return_index=True,return_inverse=True)
        masks=[np.bincount(inv,weights=mask,minlength=len(ii))>0 for mask in groups]
        ids=ix[ii//len(b)];weights=b[ii%len(b)]
        for name,a,start,end in rig.clips():
            if name=='Dead':continue
            keys=np.unique(np.concatenate([rig.accessor(s['input']).ravel() for s in a['samplers']])).astype(float)
            t=np.unique(np.r_[keys,(keys[:-1]+keys[1:])*.5,np.linspace(start,end,481),[.718] if name.startswith('Attack') else []])
            if name=='Death':t=t[t<=(.10 if side=='L' else .35)+1e-8]
            pose=rig.pose(a,t);rel=(gg.C@np.linalg.inv(pose[:,rig.names['Socket_Sword']]))[:,None]@pose
            ref=None;refvalues=None;max_actual=np.zeros(6);upper=np.zeros(6);at=np.zeros(6);exact=0
            limit=2.04 if mi%4==0 and name.startswith('Attack') else 3.
            for tt,w in zip(t,rel):
                v=np.einsum('vkij,vkj->vi',w[m.skin_nodes[m.joints[vi]],:3],bindpos,optimize=True)
                margin=np.inf if ref is None else np.linalg.norm(v-ref,axis=1).max()*1000
                # A rigid closed solid's signed depth and a fixed patch's gap are 1-Lipschitz.
                # Barycentric hand samples move at most as far as their triangle's most displaced vertex.
                if ref is None or margin>.30 or (margin>.0001 and (refvalues+margin>limit).any()):
                    pts=np.einsum('nk,nkj->nj',weights,v[ids]);d,_=solid.signed(pts)
                    val=np.array([shaft.gap(pts[mask])*1000 for mask in masks]+[max(0.,-d.min())*1000])
                    at=np.where(val>max_actual,tt,at);max_actual=np.maximum(max_actual,val)
                    ref=v;refvalues=val;margin=0;exact+=1
                upper=np.maximum(upper,refvalues+margin)
            result[f'{m.label} {side} {name}']=dict(poses=len(t),exact_BVH=exact,exact_maximum_mm=max_actual.tolist(),
                conservative_upper_mm=upper.tolist(),exact_peak_seconds=at.tolist(),limit_mm=limit)
    (p/'review/correction1/dense-grip.json').write_text(json.dumps(dict(source=rig.sha256,columns=['palm','thumb','index','middle','outer','penetration'],rows=result),indent=2))
    print(m.label,flush=True)
