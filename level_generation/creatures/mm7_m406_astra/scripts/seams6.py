"""Separate intersections in the moving fold from isolated exposed skin on the shirt."""
from shoulder6 import *
from contacts import fn
from study import groups
from photos import draw,unit
from scipy import ndimage
from collections import Counter

edges=np.sort(np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]])),axis=1)
assert (np.unique(edges,axis=0,return_counts=True)[1]==2).all()
regions=mesh['region']
sword=np.load(W/'sword.npz')
faces=np.ascontiguousarray(np.vstack([tri,sword['tri']+len(v)]),'i')
h=np.empty((10000,2),'i')
cloth=np.isin(kind,['Mail','Coif','Tabard','Dye','Binding'])
skin=kind=='Arm'
codes=np.where(skin,1,np.where(cloth,2,3))
p=np.zeros((*tri.shape,4),'f')
p[:,:,3]=codes[:,None]
def islands(b,yaw,elev,cuts):
    # 1.5 mm pixels. Only count separate patches bordered entirely by cloth, mail or edging.
    a,e=np.deg2rad([yaw,elev])
    front=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    U=unit(np.cross([0,0,1],front))
    center=b[np.unique(s['holes'])].mean(0)
    p[:,:,:3]=((b-center)@np.array([U,-np.cross(front,U),-front]).T/1.5+[340,220,3000])[tri]
    z=np.full((440,680),1.e5,'f')
    q=np.zeros_like(z)
    draw(680,440,q.ctypes.data,z.ctypes.data,len(tri),p.ctypes.data)
    ids,n=ndimage.label((q>.5)&(q<1.5),np.ones((3,3)))
    if n==0:return 0
    outside=ndimage.maximum_filter((q<.5)|(q>2.5),3)
    size=np.bincount(ids.ravel())
    size[ids[outside]]=0
    size[0]=0
    if size.max()==0:return 0
    p[:,:,3]=np.arange(len(tri))[:,None]
    z.fill(1e5)
    draw(680,440,q.ctypes.data,z.ctypes.data,len(tri),p.ctypes.data)
    p[:,:,3]=codes[:,None]
    q=q.round().astype(int)
    flagged=0
    for i in np.flatnonzero(size):
        patch=ids==i
        rim=ndimage.binary_dilation(patch,np.ones((3,3)))&~patch
        if np.any(np.isin(cuts,q[patch]).any(1)&np.isin(cuts,q[rim]).any(1)):flagged=max(flagged,int(size[i]))
    return flagged

report={}
for role in clips:
    parts=np.load(D/'samples.npz')['prop'] if role=='Attack' else np.load(W/f'{role}_prop.npy')
    before=np.load(W/'s5b/samples.npz')['v'] if role=='Attack' else np.load(W/f's4/{role}_actual.npy')
    after=np.load(D/f'{role}_actual.npy')
    assert len(parts)==len(before)==len(after)==clips[role]['keys']
    info={}
    for version,poses in [('before',before),('after',after)]:
        counts=Counter()
        shots=[]
        for k,(b,prop) in enumerate(zip(poses,parts)):
            z=np.ascontiguousarray(np.vstack([b,prop]),'d')
            n=fn(len(faces),z.ctypes.data,faces.ctypes.data,len(tri),len(faces),h.ctypes.data,len(h))
            assert n>=0
            pairs=h[:n]
            assert not (pairs>=len(tri)).any(),(role,k,pairs[(pairs>=len(tri)).any(1)])
            if version=='after':
                for i,j in pairs:
                    x,y=groups[tri[[i,j],0]]
                    assert 'Skirt' not in (x,y) and 'panels' not in regions[[i,j]],(role,k,i,j)
                    hand={'Hand','Ring1','Middle1','Pinky1','Thumb1','Index1','Forearm'}
                    trunk={'Spine','Spine1','Spine2','Spine3','Head','Calf','Pelvis','Thigh'}
                    assert not ({x,y}&hand and {x,y}&trunk),(role,k,i,j)
            mask=skin[pairs].any(1)&cloth[pairs].any(1)
            if mask.any():
                f=pairs[mask]
                counts.update(str(x) for x in kind[f[cloth[f]]])
            if mask.any() or role=='Attack':
                for yaw,elev in [(-8,40),(0,0),(165,15)]:
                    a=islands(b,yaw,elev,pairs[mask])
                    if a:shots.append([k,yaw,elev,a])
        info[version]=dict(crossing_pairs=counts,isolated_skin_pixels=shots)
    report[role]=info
    print(role,[(key,item['crossing_pairs'],len(item['isolated_skin_pixels']),max([x[-1] for x in item['isolated_skin_pixels']],default=0)) for key,item in info.items()],flush=True)
(out/'seams.json').write_text(json.dumps(report,indent=2))
