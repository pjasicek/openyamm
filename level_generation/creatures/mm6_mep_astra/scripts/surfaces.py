"""Blender-space distance checks using the re-evaluated skinned actor and wood."""
from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
work=P/'work'
folder=P/'review/s2'
data=np.load(work/'surface.npz')
T,tags=data['tri'],data['tags']
bind=np.load(work/'actions.npz')
B=bind['v']*1000
keys=bind['names'].tolist()
staff=np.load(work/'mep_staff.npz')['tri'].tolist()
paths=json.loads((work/'rings.json').read_text())[5:]
def tree(q,f):return BVHTree.FromPolygons(q.tolist(),f,all_triangles=True)
def gaps():
    skin=tree(B,T.tolist())
    depths={}
    for name,p in zip(keys,bind['h']*1000):
        if not any(k in name for k in ('Index','Pinky','Thumb','Middle','Ring')):continue
        point,normal,face,distance=skin.find_nearest(p)
        depths[name]=float(np.dot(normal,np.asarray(point)-p))
    print('digit joint depths',len(depths),min(depths.values()),max(depths.values()))
    v=np.load(work/'Standing_actual.npy')[0]
    wood=np.load(work/'Standing_wood.npy')[0]
    shaft=tree(wood,staff)
    faces=T[np.isin(tags,['Hand','Nail'])&(T.min(1)>=5284)]
    groups=[np.isin(faces,path[1:]).any(1) for path in paths]
    grid=np.array([[a,b,12-a-b] for a in range(13) for b in range(13-a)])/12
    witnesses=[]
    for group in [~np.any(groups,axis=0),*groups]:
        ids=faces[group]
        points=(grid@v[ids]).reshape(-1,3)
        k=np.argmin([shaft.find_nearest(p)[3] for p in points])
        j,i=divmod(k,len(grid))
        witnesses.append((ids[j],grid[i]))
    # Grip-space drift in audit.py bounds the motion of the *whole* surface.
    # Also track the closest sampled material point on each pad at every held tick.
    checks={}
    legs=T[np.isin(tags,['Trousers','Roll','Shin','Foot','Strap','Sole'])].tolist()
    for role,info in json.loads((folder/'metrics.json').read_text()).items():
        v=np.load(work/(role+'_actual.npy'),mmap_mode='r')
        w=np.load(work/(role+'_wood.npy'),mmap_mode='r')
        pad=[];leg=[];free=[]
        left=T[np.isin(tags,['Hand','Nail'])&(T.min(1)<5284)]
        body=T[T.max(1)<4612].tolist()
        samples=np.unique(left)
        for k,(q,stick) in enumerate(zip(v,w)):
            shaft=tree(stick,staff)
            if k<info['held']:
                pad.append([shaft.find_nearest(bary@q[t])[3] for t,bary in witnesses])
            cloth=tree(q,legs)
            leg.append(min(cloth.find_nearest(p)[3] for p in stick))
            torso=tree(q,body)
            free.append(min(torso.find_nearest(q[i])[3] for i in samples))
        item=checks[role]=dict(held=len(pad),min_leg_to_wood_vertex_mm=min(leg),
                              min_free_hand_vertex_mm=min(free))
        if pad:
            item['pad_witness_min_max_mm']=np.stack((np.min(pad,0),np.max(pad,0)),axis=1).tolist()
            assert np.max(np.array(pad)[:,[0,2,3,4,5]])<.65
        print(role,item['held'],round(min(leg),2),round(min(free),2),flush=True)
    (folder/'surfaces.json').write_text(json.dumps(dict(joint_depths_mm=depths,clips=checks),indent=2))
    assert len(depths)==30 and min(depths.values())>0
gaps()
