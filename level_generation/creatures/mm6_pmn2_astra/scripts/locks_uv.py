"""Rotate the main scalp chart toward V. Let the other islands turn freely."""
import sys,json,numpy as np,tempfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work/s3a'
import subprocess
shared=P.parent/'claude_shared'
sys.path.insert(0,str(shared))
from sparrow_pack import outlines

data=dict(np.load(work/'head_uv.npz'))
uv=data['uv'].copy()
q=data['positions'].astype(float)
groups=np.unique(data['island'],return_inverse=True)[1]
hair=data['tags']=='Hair'
a,b,c=q.transpose((1,0,2))
area=np.cross(b-a,c-a)
# Comb from the forehead, over the crown and down to the nape.
flow=np.cross([-1,0,0],q.mean(1)-[0,-.032,1.66])
d=np.linalg.pinv(q[:,1:]-q[:,:1])@(uv[:,1:]-uv[:,:1])
x,y=np.einsum('ij,ijk->ik',flow,d).T
theta=np.arctan2(y,x)
assert not (work/'uv.blend').exists()
fixed=[]
for k in np.unique(groups):
    take=(groups==k)&hair
    if take.sum()<500:continue
    fixed.append(k)
    main=np.angle(np.sum(np.linalg.norm(area[take],axis=1)*np.exp(2j*theta[take])))/2
    rot=main-np.pi/2
    cs,sn=np.cos(rot),np.sin(rot)
    uv[groups==k]=uv[groups==k]@np.array([[cs,-sn],[sn,cs]])
    print('Hair faces',take.sum(),'rotation',np.degrees(rot),flush=True)
# Search small changes of direction at fixed density. Keep four pixels of separation.
area=np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2
def rotate(q,deg):
    a=np.deg2rad(deg)
    return q@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
assert len(fixed)==1
for coverage,angle in [(.70,0),(.68,0),(.658,0),(.658,5),(.658,-5),(.658,10),(.658,-10)]:
    sample=uv*np.sqrt(coverage/area)
    pick=groups==fixed[0]
    sample[pick]=rotate(sample[pick],angle)
    items=[]
    for i,p in enumerate(outlines(sample,groups,1024)):
        coords=np.array(p.exterior.coords)[:-1]
        rotation=dict(mode='stepped',step=180) if i in fixed else dict(mode='continuous')
        items.append(dict(id=i,demand=1,orientation=dict(rotation=rotation),
                     shape=dict(type='simple_polygon',data=(coords if p.exterior.is_ccw else coords[::-1]).tolist())))
    with tempfile.TemporaryDirectory(dir=work) as folder:
        path=Path(folder)
        (path/'locks.json').write_text(json.dumps(dict(name='locks',strip_height=1024.,min_item_separation=4.,items=items)))
        subprocess.run([shared/'sparrow_venv/bin/sparrow','-i','locks.json','-t','6'],cwd=path,check=True,stdout=subprocess.PIPE)
        sol=json.loads((path/'output/final_locks.json').read_text())['solution']
    print(coverage,angle,sol['strip_width'],flush=True)
    if sol['strip_width']>1024:continue
    for item in sol['layout']['placed_items']:
        pick=groups==item['item_id']
        t=item['transformation']
        sample[pick]=rotate(sample[pick],t['rotation'])+np.array(t['translation'])/1024
    assert sample.min()>0 and sample.max()<1
    data['uv']=sample.astype('f').astype(float)
    np.savez(work/'head_uv.npz',**data)
    (P/'review/s3a/hair.json').write_text(json.dumps(dict(charts=fixed,angle_from_v=angle,coverage=coverage),default=int))
    break
else:
    raise RuntimeError('No aligned head packing met the coverage target')
