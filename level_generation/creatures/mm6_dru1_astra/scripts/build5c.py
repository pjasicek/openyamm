"""Cut the old skin from each level, insert the donor disk and close the hairline and throat."""
from atlas5c import *
from form5c import cloth,arm_ids

def subset(attrs,t):
    ids,remap=np.unique(t,return_inverse=True)
    return {k:x[ids] for k,x in attrs.items()},remap.reshape(t.shape)

def merge(parts):
    attrs={k:np.vstack([a[k] for a,t in parts]) for k in parts[0][0]}
    counts=np.cumsum([0]+[len(a['POSITION']) for a,t in parts])
    return attrs,np.vstack([t+i for (a,t),i in zip(parts,counts)])

def seam_uv(t,side,reserved):
    # The zip walks both rims once. Give the two margins separate rows of the atlas.
    f=t.ravel()
    u=np.empty((len(t),3))
    top=bottom=0
    for j,(a,b,c) in enumerate(t):
        u[j]=top,j+1,bottom
        if b>=offset:top=j+1
        else:bottom=j+1
    u=u.ravel()
    return np.c_[.01+.98*u/len(t),np.where(f>=offset,.24,.76)*reserved/side]

def atlas(l,g,h,f,m,bridge,v,uv,edits,tones=None):
    side,res=int(m['side']),int(m['reserved'])
    ink=np.empty((len(v),3))
    for j,(hostslot,faceslot) in enumerate(zip(material_maps(g,h[0]),material_maps(donor,f[0]))):
        dest=np.empty((side,side,3),np.uint8)
        for k,(gl,slot,item) in enumerate([(g,hostslot,h),(donor,faceslot,f)]):
            src=np.asarray(img(gl,slot))[:,:,:3]
            if j==0 and tones is not None:src=tones(l,k,item,src)
            use=m['use']==k
            xy=m['xy'][use]
            if k or m['scale']==1:
                x,y=xy.round().astype(int).T
                dest[use]=src[y.clip(0,len(src)-1),x.clip(0,len(src)-1)]
            else:
                for ch in range(3):
                    dest[:,:,ch][use]=nd.map_coordinates(src[:,:,ch],xy.T[::-1],order=1,mode='nearest')
            if j==0:
                _,a,ids,t,_=item
                idx=t.ravel()
                ink[ids[idx]]=sample([src],a['TEXCOORD_0'][idx],np.zeros(len(idx)))
        if j==0:
            # Extend the donor's skin tone through the narrow join. Darken the hair side.
            ink0=ink[bridge.ravel()]
            pos=v[bridge.ravel()]
            x,y,z=pos.T
            brow=(z>1575)&(abs(x)<45)
            skin=(z<1463)&(y<-2)
            inside=bridge.ravel()>=offset
            ink0[brow&~inside]=([213,147,108] if tones else [201,141,104])
            central=brow&inside&(abs(x)<36)
            ink0[central]=([226,158,116] if tones else [216,153,116])
            ink0[skin&~inside]=[207,151,117]
            band=np.zeros((res,side,3))
            for inside0 in (True,False):
                take=inside==inside0
                ix=uv[take,0]*side
                order=np.argsort(ix)
                row=np.stack([np.interp(np.arange(side),ix[order],c[order]) for c in ink0[take].T],1)
                alpha=np.clip(((np.arange(res)+.5)/res-.24)/.52,0,1)
                band+=row*(1-alpha if inside0 else alpha)[:,None,None]
            dest[:res]=band
        else:dest[:res]=[0,194,0] if j==1 else [128,128,255]
        image_edit(g,hostslot,Image.fromarray(dest),edits)

def skin_data(v,wt,ids,a):
    a['POSITION']=gltf(v[ids]*.001)
    q=wt[ids]
    keys=np.argsort(-q)[:,:4]
    a['JOINTS_0']=keys
    a['WEIGHTS_0']=np.take_along_axis(q,keys,1)
    assert abs(a['WEIGHTS_0'].sum(1)-1).max()<1.e-6

def carry_normals(a,t,before):
    old=vertex_normals(before,t)
    after=vertex_normals(a['POSITION'],t)
    axis=np.cross(old,after)
    angle=np.arctan2(norm(axis,axis=1),(old*after).sum(1))
    take=angle>1e-5
    a['NORMAL'][take]=unit(Rotation.from_rotvec(unit(axis[take])*angle[take,None]).apply(a['NORMAL'][take]))

def head_part(g,l,v,wt,edits,tones=None,normals=None):
    h,f=topology(l,g)
    hp,a,hi,ht,outer=h
    _,b,fi,ft,inner=f
    bridge=join_loops(v,inner,outer)
    t=np.vstack([hi[ht],fi[ft],bridge])
    edges=np.c_[t.ravel(),np.roll(t,-1,1).ravel()]
    assert len(np.unique(edges,axis=0))==len(edges) and len(boundary(t))==16
    m=layout(l,g,h,f)
    u=seam_uv(bridge,int(m['side']),int(m['reserved']))
    atlas(l,g,h,f,m,bridge,v,u,edits,tones)
    a['TEXCOORD_0'],b['TEXCOORD_0']=m['uvh'],m['uvf']
    previous=a["POSITION"]
    skin_data(v,wt,hi,a)
    if normals is not None:carry_normals(a,ht,previous)
    skin_data(v,wt,fi,b)
    if normals is not None:b['NORMAL']=normals(fi-offset,b['NORMAL'])
    n=vertex_normals(v,t)
    for ids,d,ix in [(hi,a,ht),(fi,b,ft)]:
        n[ids[ix]]=blender(d['NORMAL'])[ix]
    # Continue the skin planes across the forehead and into the neck.
    neck=outer[(v[outer,2]<1455)&(v[outer,1]<0)]
    n[neck]=unit(np.c_[v[neck,0]*1.45,v[neck,1],np.full(len(neck),-14)])
    a['NORMAL'][np.isin(hi,neck)]=gltf(n[hi[np.isin(hi,neck)]])
    edge=n[bridge.ravel()]
    xyz=v[bridge.ravel()]
    top=(xyz[:,2]>1573)&(abs(xyz[:,0])<52)&(bridge.ravel()<offset)
    edge[top]=unit(np.c_[xyz[top,0]/51,-np.ones(sum(top)),np.full(sum(top),.10)])
    z={'NORMAL':gltf(edge),'TEXCOORD_0':u}
    skin_data(v,wt,bridge.ravel(),z)
    attrs,ind=merge([subset(a,ht),subset(b,ft),(z,np.arange(bridge.size).reshape(-1,3))])
    return hp,attrs,ind,t

def assemble(l,g,edits,change=None,tones=None):
    original,w0=readlevel(l)
    v=np.vstack([margins(original.copy()),placed()])
    wt=np.zeros((len(v),w0.shape[1]))
    wt[:offset]=w0
    wt[offset:,5]=1
    normals=change(l,v,wt) if change else None
    pr,a,t,canonical=head_part(g,l,v,wt,edits,tones,normals)
    bp,b,bt=raw(g,l,0)
    _,ids=cKDTree(original).query(blender(b['POSITION'])*1000)
    previous=b['POSITION'].copy()
    changed=np.isin(ids,cloth)
    b['POSITION'][changed]=gltf(v[ids[changed]]*.001)
    frozen=np.isin(ids,arm_ids)
    unchanged=b["NORMAL"][frozen]
    carry_normals(b,bt,previous)
    b["NORMAL"][frozen]=unchanged
    # Equal shading and skinning across the shared lower neck boundary under the torc.
    for k in range(1518,1534):
        select=norm(blender(a['POSITION'])*1000-v[k],axis=1)<.001
        assert select.any() and (ids==k).any()
        both=unit(np.vstack([a['NORMAL'][select],b['NORMAL'][ids==k]]).mean(0))
        a['NORMAL'][select]=both
        b['NORMAL'][ids==k]=both
        for key in ['POSITION','WEIGHTS_0','JOINTS_0']:
            a[key][select]=b[key][ids==k][0]
    cloth_start=len(bt)+g.json['accessors'][pr['indices']]['count']//3
    mesh_edit(g,pr,a,t,edits)
    mesh_edit(g,bp,b,bt,edits)
    if change:
        np.savez(bs/f'level{l}.npz',v=v,w=wt,head=canonical,body=ids[bt],
                 cloth_start=cloth_start)
    return a,t,v,canonical

def build():
    g=Glb(new)
    edits={}
    assemble(0,g,edits)
    replace_views(g,edits)
    g.write(floor)
    print(floor,flush=True)
if __name__=='__main__':build()
