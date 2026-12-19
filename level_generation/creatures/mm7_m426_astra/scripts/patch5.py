"""Reproject paint onto collapsed faces when the source chart no longer describes their interior."""
from daylight import *
from export4 import transfer
from scipy import ndimage as nd
def lookup(m,uv):
    rgb,mask,ramp,_=m
    v=sample(rgb,uv.reshape(-1,2))
    if mask is not None:v=tint(v,sample(mask,uv.reshape(-1,2)),ramp)
    return v.reshape(*uv.shape[:-1],3)*255
def source(key,l):
    ref=np.load(work/f'{key}{l}_proj.npz')
    a=ref['weights']
    use=(a.min(1)>0.001)
    return ref['uv'][:,use],ref['idx'][:,use],a[use]
def reduced(key,level):
    stem={'body':'m426','head':'m426_head','wand':'m426_wand'}[key]
    maps={}
    # Keep half-resolution cloth for the cords and the eye contours through the last switch.
    for ch in ['basecolor','normal','orm','region_mask']:
        path=tex/f'{stem}_{ch}.png'
        if not path.exists():continue
        img=Image.open(path)
        h=((512 if level==1 else 256) if key=='wand' else (1024 if level==1 else 512))
        maps[ch]=np.asarray(img.reduce(img.height//h))
    return maps
def plan(key,l):
    ref,idx,w=source(key,l)
    a=np.load(work/f'{key}_uv.npz')
    t=np.load(work/f'{key}{l}_proj.npz')['f']
    if key=='head':
        if 'library' in sys.argv:
            lib=np.load(work/f'library{l}.npz')
            uv=lib['charts'][lib['regions']=='head'].astype(float)
        else:uv=np.load(work/f'head{l}.npz')['uv'].astype(float)
    else:
        v,f,n=(bind,T[a['which']],N[a['which']]) if key=='body' else (wand['v'],wand['tri'],wand['normals'])
        uv=transfer(v,f,a['uv']*[1,-1]+[0,1],n,t)[0]
    small=reduced(key,l)
    errors=[]
    for tier in ('abc' if key=='body' else 'a'):
        full=textures(key,tier)
        m=(small['basecolor'],small.get('region_mask'),full[2],None)
        errors.append(abs(lookup(m,w@uv)-lookup(full,ref)).mean(2))
    err=np.maximum.reduce(errors)
    patch=np.where((err[:,0]>14)|(err.mean(1)>9)|(err.max(1)>37))[0]
    # Retain low-contrast local detail on the iris and the thin arm inlay.
    labels=np.load(work/f'{key}_uv.npz')['tags'][idx[:,0]]
    patch=np.union1d(patch,np.flatnonzero(np.isin(labels,['Inlay','Pupil','Iris'])&(err.mean(1)>3)))
    for tag in np.unique(labels):
        region=labels==tag
        if region.sum()<=8:
            patch=np.union1d(patch,np.flatnonzero(region&((err.mean(1)>5)|(err[:,0]>5))))
    size=6 if key=='wand' else 12
    print(key,l,len(t),len(patch),flush=True)
    np.savez(work/f'{key}{l}_plan.npz',uv=uv,patch=patch,size=size)
def finish(key,l):
    data=np.load(work/f'{key}{l}_plan.npz')
    patch,uv,n=data['patch'],data['uv'],int(data['size'])
    small=reduced(key,l)
    height,width=small['basecolor'].shape[:2]
    uv*=[width,height]
    # Sample independent islands at texel centres and extend every edge into its own gutter.
    if 'library' in sys.argv:
        small={k:np.pad(v,((0,0),(0,2048-width),(0,0)),mode='edge') for k,v in small.items()}
        width=2048
    stride=24 if key=='wand' else 32
    if key=='head' and l==2 and len(patch)>128:stride=30
    gap=(stride-n-1)//2
    assert gap>=8
    cols=width//stride
    extra=((len(patch)+cols-1)//cols*stride+15)//16*16
    if len(patch):
        src=np.load(work/f'{key}{l}_bake.npz')
        xy=np.rint(src['weights'][:,1:]*n).astype(int)
        # Group related colours so deep mip levels average nearby surface colours.
        labels=np.load(work/f'{key}_uv.npz')['tags'][np.load(work/f'{key}{l}_proj.npz')['idx'][patch,0]]
        pos=np.argsort(np.argsort(labels,kind='stable'))
        off=np.c_[pos%cols*stride,height+pos//cols*stride]
        uv[patch]=off[:,None]+gap+.5+np.array([[0,0],[n,0],[0,n]])
        blank=np.ones((stride,stride),bool)
        blank[xy[:,1]+gap,xy[:,0]+gap]=False
        nearest=nd.distance_transform_edt(blank,return_distances=False,return_indices=True)
        for k,img in small.items():
            stem={'body':'m426','head':'m426_head','wand':'m426_wand'}[key]
            raw=np.asarray(Image.open(tex/f'{stem}_{k}.png'))
            x=sample(raw,src['uv'].reshape(-1,2))
            islands=np.zeros((len(patch),stride,stride,3),'u1')
            islands[:,xy[:,1]+gap,xy[:,0]+gap]=np.rint(255*x).reshape(len(patch),-1,3)
            img=np.pad(img,((0,extra),(0,0),(0,0)),mode='edge')
            for (u,v),piece in zip(off,islands):
                img[v:v+stride,u:u+stride]=piece[tuple(nearest)]
            small[k]=img
    uv/=[width,height+extra]
    assert np.abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()>1.e-10
    np.savez(work/f'{key}{l}_maps.npz',uv=uv,**small)
if __name__=='__main__':
    for l in [2,3]:
        for key in ['head','body','wand']:
            (plan if sys.argv[1]=='plan' else finish)(key,l)
