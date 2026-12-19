"""Read-only checks on the frozen local handoff and approved stage 2b tracks."""
import hashlib
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

P=Path(__file__).resolve().parents[1]
w=P/'work/s3a'
review=P/'review/s3a'
def read(key):return json.loads((review/(key+'.json')).read_text())

def shells(v,t):
    edge=np.vstack([t[:,[i,(i+1)%3]] for i in range(3)])
    pairs=set(map(tuple,edge))
    assert len(edge)==len(pairs) and pairs==set(map(tuple,edge[:,::-1]))
    a,b,c=v[t].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    area=np.linalg.norm(cross,axis=1)*.5
    count,labels=connected_components(coo_matrix((np.ones(len(edge)),edge.T),shape=(len(v),len(v))))
    volume=np.bincount(labels[t[:,0]],weights=np.einsum('ij,ij->i',a,cross)/6,minlength=count)
    assert np.all(volume>0) and area.min()>0
    print(len(t),'triangles in',count,'closed shells. Smallest face',area.min(),'mm²')

mesh=np.load(w/'bound.npz')
staff=np.load(w/'pole.npz')
t=mesh['tri']
v=mesh['v']*1000
assert len(t)==11988 and len(staff['tri'])==592 and np.isclose(v[:,2].max(),1800)
shells(v,t)
shells(staff['v'],staff['tri'])
mouth=v[602,2]-v[[611,1789],2]
tips=v[[2035,2037,876,874,904],2]
print('Mouth drops and five lock heights (mm)',mouth,tips)
assert np.all(abs(mouth)<1)
original=P/'work/s3b/original'
if original.exists():
    before=np.load(original/'bound.npz')
    for key in ('tri','tag','W','uv','head','wood'):assert np.array_equal(before[key],mesh[key]),key
    assert 6<(v[876,2]-before['v'][876,2]*1000)<8
    assert np.sum((mesh['v']!=before['v']).any(axis=1))==10
else:
    assert np.all((abs(np.diff(tips))>=10)&(abs(np.diff(tips))<=15))
assert read('collar')['samples']==[[i,j,0,0] for i in range(9) for j in range(0,360,10)]
for key,total in [('actual',735),('neutral',1),('skin',1240)]:
    samples=read('contact_'+key).values()
    assert sum(s['frames'] for s in samples)==total and all(not s['hits'] for s in samples)
baseline=np.load(w.parent/'actions.npz')
rig=np.load(w/'actions.npz')
arms=read('arm')['clips']
assert len(arms)==10 and arms.keys()==read('contact_actual').keys()==read('metrics').keys()
assert np.array_equal(baseline['names'],rig['names']) and np.array_equal(mesh['v'],rig['v'].astype('f'))
for role,sides in arms.items():
    for k in (role+'X',role+'R'):assert np.array_equal(baseline[k],rig[k])
    old,new=[np.load(path/(role+'_actual.npy'),mmap_mode='r') for path in (w.parent,w)]
    assert np.array_equal(old[:,3316:],new[:,3316:]),role
    for side in ('L','R'):
        assert sides[side]['hand_in_body_cm']==sides[side]['forearm_in_body_cm']==0
assert (review/'gait.txt').read_text().strip().endswith('PASSED')

hashes=read('freeze')
assert len(hashes)==11
for f,value in hashes.items():assert hashlib.sha256((P/f).read_bytes()).hexdigest()==value,f
for name,order in [('body',[1,3,2,4]),('head',[6,8,9,10])]:
    spec=json.loads((P/f'requests/{name}_retexture.json').read_text())
    assert spec['enable_original_uv'] and spec['enable_pbr'] and spec['texture_resolution']=='4k'
    assert spec['model_url']=='@file:requests/'+name+'.glb'
    refs=spec['multiview_image_urls']
    assert [int(Path(f).name[:2]) for f in refs]==order
    for f in refs:
        assert f.startswith('@file:requests/references/') and f[6:] in hashes
        im=np.asarray(Image.open(P/f[6:]))
        raw=np.asarray(Image.open(P/'references_hd'/Path(f).name).convert('RGBA'))
        assert np.array_equal(im,np.where(raw[:,:,3:]>=128,raw[:,:,:3],128))

for part in ['body','head','staff']:
    m,=read(part+'_quality')['materials']
    a=read(part+'_overlap')
    b=read('reimport')[part]
    assert b['triangles']==a['triangles']==m['triangles']
    assert b['max_position_error_m']<1e-6 and b['max_uv_error']<1e-6
    assert a['overlaps']==a['reversed']==0
    assert m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    ids=np.load(w/(part+'_faces.npy'))
    for mode in ('ao','normal','object'):
        im=np.asarray(Image.open(P/f'textures/bakes/{part}_{mode}.png').convert('RGB'))
        take=ids if ids.shape==im.shape[:2] else ids[1::2,1::2]
        samples=im[take>=0]
        if mode=='ao':assert np.ptp(samples)>0
        else:assert abs(np.linalg.norm(samples/127.5-1,axis=1)-1).max()<.01
    print(part,m['atlas_pct'],m['stretch_p90'],m['fragment_surface_pct'])
assert len(read('native')['frames'])==59
mask=np.array(Image.open(P/'textures/pmn2_region_mask.png').convert('RGB'))
assert mask.shape==(1024,1024,3) and np.ptp(mask[:,:,0])==255 and not mask[:,:,1:].any()
for name,count,cols,width,height in [('arm',9,4,450,438),('tier',4,3,454,640)]:
    image=np.asarray(Image.open(review/(name+'s.png')))
    for row in range(count):
        raw=np.asarray(Image.open(w/f'{name}{row}.png'))
        for col in range(cols):
            y,x=41+row*(height+26),10+col*(width+3)
            assert np.array_equal(image[y:y+height,x:x+width],raw[:,col*width:(col+1)*width])
print('Stage 3a checks passed')
