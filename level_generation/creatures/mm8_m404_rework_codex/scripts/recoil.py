"""Find the smallest smooth neck recoil that actually clears the blade and guard on all four visible meshes."""
from pathlib import Path
import sys
import json,numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
EXPORT=ROOT/'export/mm8_m404.glb';SWORD=ROOT/'work/before_rework/mm8_m404_sword.glb'
sys.path.insert(0,str(ROOT.parent/'claude_shared/gates'))
import run_gates as gg
rig=gg.Glb(EXPORT);meshes=gg.load_meshes(rig)[:4];swords=gg.load_meshes(gg.Glb(SWORD))
n=rig.names['B_Neck'];anim=next(v for v in rig.doc['animations'] if v['name']=='Hit')
keys=np.unique(np.concatenate([rig.accessor(s['input']).ravel() for s in anim['samplers']]))
times=np.unique(np.r_[keys,np.linspace(0,.5,481),(keys[:-1]+keys[1:])/2])
poses=rig.pose(anim,times)
def weight(t):
    # A hit twists the face away and eases back into the existing recoil.
    return np.sin(np.pi*np.clip(t/.12,0,1))**2
def bvh(pts,faces):return BVHTree.FromPolygons(pts.tolist(),faces,all_triangles=True)
sections=[]
for body,sw in zip(meshes,swords):
    head=body.weight(['B_Head','Jaw','B_Neck','Neck*'])>.5
    faces=body.faces[head[body.faces].all(1)];ix,ff=np.unique(faces,return_inverse=True)
    mask=sw.rest[:,2]>.1;sf=sw.faces[mask[sw.faces].all(1)].tolist();obs=[]
    for i,w in enumerate(poses):
        sword=gg.transform(w[rig.names['Socket_Sword']]@np.linalg.inv(gg.C),sw.rest)
        obs.append(bvh(sword,sf))
    sections.append((body,ix,ff.reshape(-1,3).tolist(),obs))
sub=[n]
for i in sub:sub.extend(rig.nodes[i].get('children',[]))
def test(deg):
    bad=[]
    for l,(mesh,ix,fc,props) in enumerate(sections):
        hit=[]
        for i in np.flatnonzero(times<.15):
            w=poses[i].copy();j=sub;rot=np.array(Matrix.Rotation(np.deg2rad(deg*weight(times[i])),3,'Z'))
            pivot=w[n,:3,3].copy();w[j,:3,3]=(w[j,:3,3]-pivot)@rot.T+pivot
            w[j,:3,:3]=rot@w[j,:3,:3]
            head=bvh(mesh.posed(w)[ix],fc)
            if head.overlap(props[i]):hit.append(float(times[i]))
        bad.append(hit)
    return bad
trials={};angle=0
for angle in (0,4,8,12,16,20,24,-8,-16):
    tries=test(angle);trials[angle]=[len(a) for a in tries]
    if not any(tries):break
else:raise RuntimeError('No acceptable small neck recoil '+str(trials))
(ROOT/'review/recoil.json').write_text(json.dumps(dict(samples=len(times),range_s=[0,.12],degrees=angle,all_lod_hit_counts=trials),indent=2)+'\n')
