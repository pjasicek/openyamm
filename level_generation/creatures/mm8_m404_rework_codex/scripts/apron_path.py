"""Find waist-hinged leather motion that clears the actual thigh/knee triangles at all colour LODs."""
from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
rig=gg.Glb(p/'work/correction1/seams.glb');meshes=gg.load_meshes(rig)[:4];bone=rig.names['B_Loincloth'];pel=rig.names['B_Pelvis']
def select(m,s):
    ff=m.faces[s[m.faces].all(1)];ix,f=np.unique(ff,return_inverse=True)
    return ix,f.reshape(-1,3).tolist()
def bvh(pts,faces):return BVHTree.FromPolygons(pts.tolist(),faces,all_triangles=True)
sections=[]
for m in meshes:
    weight=m.weight(['B_Loincloth']);mask=weight>=.5
    vi,f=select(m,mask);ki,kf=select(m,(m.weight(['B_*_Thigh','B_*_Calf','*_HorseLink'])>.5)&~mask)
    j=m.bone_names.index('B_Loincloth')
    sections.append((m,vi,f,ki,kf,weight[vi],m.bind[j]))
result={}
for name,a,st,en in rig.clips():
    if name not in ['Jog','Death']:continue
    times=np.linspace(st,en,round((en-st)*96)+1);angles=np.arange(-40,42,2);cost=[];raw=[]
    for t,w in zip(times,rig.pose(a,times)):
        axis=(w[pel]@np.linalg.inv(rig.rest[pel]))[:3,:3]@np.array([1.,0,0]);pivot=w[bone,:3,3]
        rotations=[np.array(Matrix.Rotation(np.deg2rad(float(deg)),3,Vector(axis))) for deg in angles]
        totals=np.zeros(len(angles));floor=np.zeros(len(angles))
        for m,vi,ff,ki,kf,weights,bind in sections:
            x=m.posed(w);obs=bvh(x[ki],kf);pos=x[vi];base=gg.transform(w[bone]@bind,m.vertices[vi])-pivot
            for i,rot in enumerate(rotations):
                proposed=pos+(base@rot.T-base)*weights[:,None]
                totals[i]+=len(bvh(proposed,ff).overlap(obs))
                floor[i]=max(floor[i],-proposed[:,2].min()*1000)
        raw.append(totals)
        cost.append(totals*5+floor*100+abs(angles)*.011)
    raw=np.array(raw);cost=np.array(cost);zero=np.flatnonzero(angles==0)[0]
    cost[[0,-1],:]+=abs(angles)*250
    v=cost[0];prev=[]
    for row in cost[1:]:
        trans=(angles[:,None]-angles)**2*.30+v
        ix=trans.argmin(1);prev.append(ix);v=trans[np.arange(len(ix)),ix]+row
    ix=[int(v.argmin())]
    for b in prev[::-1]:ix.append(int(b[ix[-1]]))
    ix=ix[::-1];degrees=angles[ix]
    result[name]=dict(times=times.tolist(),degrees=degrees.tolist(),baseline_pairs=raw[:,zero].tolist(),
                      chosen_pairs=raw[np.arange(len(ix)),ix].tolist())
(p/'work/correction1/apron-path.json').write_text(json.dumps(result,indent=2))
