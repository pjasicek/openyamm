"""Bake cloth-joint clearance against the tunic and boots on every LOD using the posed surfaces."""
from pathlib import Path
import json
import sys
import numpy as np

p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
import run_gates as geo
from glb_pose import Glb
sys.path.insert(0,str(p/'scripts'))
import swing_cape
src=p/'export/mm6_cle.glb';g=geo.Glb(src);out=Glb(src)
cloth=[i for i,n in enumerate(g.nodes) if n.get('name','').startswith('Cloak')]
names=[g.nodes[i]['name'] for i in cloth]
level_gain=np.array([.38+.20*int(n[-1]) for n in names])
meshes=geo.load_meshes(g)[:4]
parts=[]
for mesh in meshes:
    selection=mesh.select({'component_seeds':[[0,.22,.35]]})
    assert np.all(selection[mesh.weight(['Cloak*'])>.95])
    shape=geo.Surface(mesh,selection,cap=True,opening={'axis':[0,0,1]})
    samples=np.flatnonzero(mesh.weight(['Bip01 * Calf','Bip01 * Thigh'])>=.7)
    weights=np.column_stack([mesh.weight([n]) for n in names])
    parts.append((mesh,shape,samples,weights))
def clearance(points,offset):
    worst=0.
    for base,(mesh,surface,ids,weights) in zip(points,parts):
        moved=base+weights@offset;surface.build(moved)
        depth,_=geo.penetration(surface,moved[ids])
        worst=max(worst,depth)
    return worst
def drape_direction(pose):
    # The rear panel must clear each leg on its outer side, including while the wearer is prone.
    chest=g.names['Bip01 Spine2']
    rear=pose[chest,:3,:3]@np.linalg.inv(g.rest[chest,:3,:3])
    native=np.column_stack([.32*np.tanh(g.rest[cloth,0,3]*5),np.ones(len(cloth)),np.zeros(len(cloth))])
    dirs=native@rear.T;dirs[:,2]=np.maximum(dirs[:,2],0)
    return dirs/np.linalg.norm(dirs,axis=1)[:,None]*level_gain[:,None]
def settle(points,direction,start):
    # Search outward from the last clear fold. The same displacement serves colour and shadow at every LOD.
    best=(np.inf,start)
    for value in np.r_[np.arange(start,.46,.014),.46]:
        depth=clearance(points,direction*value)
        if depth<1.10:return value
        if depth<best[0]:best=(depth,value)
    return best[1]
report={}
for index,(clip,anim,start,end) in enumerate(g.clips()):
    frames=geo.sample_grid(start,end,48)
    if clip in ('Attack','Cast'):frames=np.unique(np.r_[frames,.541])
    poses=g.pose(anim,frames)
    posed=[[mesh.posed(w) for mesh in meshes] for w in poses]
    if clip in ('Jog','Running'):
        report[clip]={'collar_swing_deg':swing_cape.fit(g,out,index,frames,poses,posed,parts,cloth)}
        print(clip,report[clip],flush=True);continue
    dirs=np.array([drape_direction(w) for w in poses])
    extension=np.array([settle(points,d,0.) for points,d in zip(posed,dirs)])
    if not extension.any():
        report[clip]=0.;continue
    for _ in range(2):
        # Extend a physical deflection into adjacent frames, limiting the travel of each cloth key.
        for t in range(1,len(frames)):
            extension[t]=max(extension[t],extension[t-1]-.014)
        for t in reversed(range(len(frames)-1)):
            extension[t]=max(extension[t],extension[t+1]-.014)
        for t in range(len(frames)):
            extension[t]=settle(posed[t],dirs[t],extension[t])
    shifts=dirs*extension[:,None,None]
    if clip in ('Standing','Walking','Jog','Running','Fidget'):
        shifts[-1]=shifts[0]
    if clip=='Dead':shifts[:]=shifts[0]
    if clip=='Death':fall_last=shifts[-1].copy()
    if clip=='Dead' and 'fall_last' in globals() and np.max(np.abs(fall_last-shifts[0]))<.008:shifts[:]=fall_last
    edited=out.json['animations'][index];assert edited['name']==clip
    times=out.append_accessor(frames,'SCALAR')
    for j,node in enumerate(cloth):
        parent=g.parents[node]
        delta=shifts[:,j]-(shifts[:,cloth.index(parent)] if parent in cloth else 0)
        if abs(delta).max()<1e-7:continue
        parent_inv=np.linalg.inv(poses[:,parent])
        local=(parent_inv@poses[:,node])[:,:3,3]+(parent_inv[:,:3,:3]@delta[:,:,None]).squeeze(2)
        sampler={'input':times,'output':out.append_accessor(local,'VEC3'),'interpolation':'LINEAR'}
        target={'node':node,'path':'translation'}
        chan=next((x for x in edited['channels'] if x['target']==target),None)
        if chan: edited['samplers'][chan['sampler']]=sampler
        else:
            edited['channels'].append({'sampler':len(edited['samplers']),'target':target})
            edited['samplers'].append(sampler)
    report[clip]=round(float(np.linalg.norm(shifts,axis=2).max()),5)
out.write(src)
(p/'work/cloth_correction_m.json').write_text(json.dumps(report,indent=2))
print(report,flush=True)
