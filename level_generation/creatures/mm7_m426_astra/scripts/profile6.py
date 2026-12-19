"""Preserve small exposed face profiles behind hair in the hit and fall poses."""
from motion_faces6 import mask
from compare6 import *
import itertools

source=work/'base6'
cuts=dict(np.load(source/'cuts2.npz'))
records={}
operations=[]
for folder in [work/f'good{i}' for i in range(1,5)]+[source]:
    lib=dict(np.load(folder/'library2.npz'))
    reg=lib['regions']
    changes=json.loads((folder/'changes2.json').read_text())
    changes.sort(key=lambda c:int(reg[c[0][0]]!='wand'))
    use=np.load(folder/'choice2.npz')['use']
    d=dict(np.load(folder/'catalog2.npz'))
    atlas=d['atlas']
    for i in np.flatnonzero(reg=='head'):
        f=tuple(lib['faces'][i])
        records[f]=(lib['charts'][i],d['normal'][i],d['uv'][i],atlas)
    for (before,after),yes in zip(changes,use):
        if not yes or any(reg[i]!='head' for i in before):continue
        old,new=map(lambda ids:set(map(tuple,lib['faces'][ids])),(before,after))
        ops=set(itertools.chain(*old))-set(itertools.chain(*new))
        operations.append((old,new,ops.pop()))
active=set(map(tuple,cuts['head']))
faces=list(records)
indices={f:i for i,f in enumerate(faces)}
tris=np.array(faces)
uv,n,tex,maps6=zip(*records.values())
uv,n,tex=map(np.array,(uv,n,tex))
atlas_id=np.array([id(t) for t in maps6])
atlases={id(t):t for t in maps6}
active_ids=np.array([indices[tuple(t)] for t in cuts['head']])
def samples(k,a,h):
    use=mask(k,a,h)
    ref=render(k,a,h,0)[0][use]@LUMA
    (width,height),ctr,span=frame(k,a,h)
    y,x=np.where(use)
    pix=(np.c_[x,y][:,None,:]*4+np.indices((4,4))[::-1].reshape(2,16).T+.5).reshape(-1,2)
    q=read_clip(poses6[k][0])
    j=poses6[k][1]
    F=camera(a).T
    pos=q['v'][j][tris]*scale4
    r=np.einsum('vj,jkl->vkl',weight,q['r'][j,:len(bones)])
    norm=np.einsum('nmij,nmj->nmi',r[tris],n)
    body,head,wand6=pose(k,2,False)
    pos[active_ids]=head[0]
    norm[active_ids]=head[1]
    pos=np.vstack([pos,body[0],wand6[0]])
    norm=np.vstack([norm,body[1],wand6[1]])
    v=(pos-ctr)@F
    v[:,:,:2]=[width*2,height*2]+v[:,:,:2]*[1,-1]*4*h/1727
    lo,hi=v[:,:,:2].min(1),v[:,:,:2].max(1)
    det=np.linalg.det(v[:,1:,:2]-v[:,:1,:2])
    ix=np.flatnonzero((lo<=pix.max(0)).all(1)&(hi>=pix.min(0)).all(1)&(det<-1.e-7))
    j,p=np.where(((lo[ix,None]<=pix)&(hi[ix,None]>=pix)).all(2))
    t=ix[j]
    ab=np.einsum('ij,ijk->ik',pix[p]-v[t,0,:2],np.linalg.inv(v[t,1:,:2]-v[t,:1,:2]))
    bary=np.c_[1-ab.sum(1),ab]
    ok=bary.min(1)>=0
    t,p,bary=t[ok],p[ok],bary[ok]
    depth=(v[t,:,2]*bary).sum(1)
    lum=np.zeros(len(t))
    trans=np.zeros((len(t),3))
    uvall=np.vstack([tex,body[2],wand6[2]])
    uvall[active_ids]=head[2]
    coords=np.einsum('ij,ijk->ik',bary,uvall[t])
    labels=np.r_[atlas_id,np.repeat(-1,len(body[0])),np.repeat(-2,len(wand6[0]))]
    labels[active_ids]=-3
    for code in np.unique(labels[t]):
        take=labels[t]==code
        if code<0:
            rgb,m,ramp,normal={-1:body,-2:wand6,-3:head}[code][4]
            values=sample(rgb,coords[take])
            if m is not None:values=tint(values,sample(m,coords[take]),ramp)
            lum[take]=values@LUMA*255.
            trans[take]=sample(normal,coords[take])*2-1 if normal is not None else [0,0,1]
        else:
            atlas=atlases[code]
            field=sample(atlas,coords[take]/atlas.shape[1::-1])*255
            lum[take]=field[:,0]
            trans[take]=field[:,1:]
    normal=unit3(np.einsum('ij,ijk->ik',bary,norm[t])@F)
    tb=unit3(np.linalg.pinv(uvall[t,1:]-uvall[t,:1])@(pos[t,1:]-pos[t,:1]))@F
    normal=unit3(normal*trans[:,2:]+tb[:,0]*trans[:,:1]-tb[:,1]*trans[:,1:2])
    sun=unit3(np.array([-.57,.71,.49]))
    light=.72*(.65+.35*np.maximum(normal[:,1],0))+.39*np.maximum(normal@sun,0)
    light*=.96*(.78+.22*np.minimum(1,abs(normal[:,2])/.55))
    lum=(lum+14.025)*light**(1/2.4)-14.025
    # Stable far-to-near compositing over the fixed body.
    order=depth.argsort()
    t,p,lum=t[order],p[order],lum[order]
    background=69.23-34.78*(pix[:,1]-.5)/(4*height-1)
    def score(live):
        draw=live[t]
        pixels=background.copy()
        pixels[p[draw]]=lum[draw]
        return abs(pixels.reshape(-1,16).mean(1)-ref).mean()
    return score,len(pos),np.unique(t[t<len(tris)])
views=[]
support=set()
for k,a in [(7,180),(8,-35),(8,180),(9,-35),(9,180)]:
    for height in (120,180):
        if k==7 and height==120:continue
        fn,npos,visible=samples(k,a,height)
        views.append(fn)
        support.update(faces[j] for j in visible)
live=np.ones(npos,bool)
live[:len(faces)]=False
live[active_ids]=True
def errors(state):return np.array([fn(state) for fn in views])
print('baseline',errors(live).round(2),flush=True)
def score(v):
    penalties=np.maximum(0,v-3.68)
    return (penalties+penalties**2*.1).sum()
def test(needed):
    trial=live.copy()
    undo=[]
    for i,(before,after,x) in enumerate(operations):
        if x not in needed:continue
        needed.update(itertools.chain(*after))
        undo.append(i)
    for i in reversed(undo):
        before,after,x=operations[i]
        end=[indices[f] for f in after]
        if not trial[end].all():return
        trial[end]=False
        trial[[indices[f] for f in before]]=True
    return trial,undo
released=[]
for step in range(30):
    err=errors(live)
    if score(err)==0:break
    best=0
    for before,after,x in operations:
        if not (before | after)&support:continue
        q=test({x})
        if q is None:continue
        state,undo=q
        gain=(score(err)-score(errors(state)))/len(undo)
        if gain>best:
            chosen=(state,undo,x)
            best=gain
    if not best:break
    live,undo,x=chosen
    for i in reversed(undo):released.append(operations.pop(i))
    print(int(x),len(undo),errors(live).round(2),flush=True)
for _ in range(10):
    changed=False
    for before,after,x in reversed(released):
        trial=live.copy()
        incoming=[indices[f] for f in before]
        if not trial[incoming].all():continue
        trial[incoming]=False
        trial[[indices[f] for f in after]]=True
        if errors(trial).max()<=3.84:
            live=trial
            changed=True
    if not changed:break
print('retained',errors(live))
out=live[:len(faces)]
cuts['head']=tris[out]
print('head',out.sum())
np.savez(work/'cuts2.npz',**cuts)
np.savez(work/'head2.npz',uv=uv[out])
