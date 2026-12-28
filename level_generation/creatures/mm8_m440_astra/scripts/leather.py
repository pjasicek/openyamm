"""Cut the vest on the skin's triangle grid, carrying the same joint influences."""
import numpy as np

def panels(v,part):
    x,y,z=v.T
    a=abs(x)
    # Each band curves around the outside of the breast, then goes over the deltoid.
    # The upper run is located by depth to keep it connected over the shoulder crown.
    chest=np.interp(y,[875,980,1010,1100,1180,1240,1310],[153,54,0,151,204,238,245])
    back=np.interp(y,[874,1015,1137,1250,1380],[159,118,0,109,159])
    mid=np.where(z>80,chest,back)
    width=np.where(z>80,np.interp(y,[900,1040,1130,1220,1360],[52,68,54,50,45]),
                   np.interp(y,[890,1030,1170,1260,1360],[53,86,109,91,46]))
    gap=np.maximum(z-np.interp(y,[900,1110,1158,1190],[138,222,227,153]),-z+8)
    s=np.minimum(width-abs(a-mid),gap)
    crown=np.interp(z,[-103,0,80,169],[135,179,226,270])
    upper=np.minimum.reduce([47-abs(a-crown),y-1298,222-z,z+89])
    s=np.maximum(s,upper)
    s=np.minimum(s,np.maximum.reduce([a-209,1235-y,92-z]))
    s=np.minimum(s,np.maximum.reduce([a-170,1165-y,99-z]))
    ok=np.isin(part,['Barrel','Nape','ArmL','ArmR'])
    return np.where(ok,np.minimum(s,y-894),-75.)

def normals(v,f):
    a,b,c=v[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    field=np.zeros_like(v)
    for k in range(3):np.add.at(field,f[:,k],n)
    return field/np.maximum(np.linalg.norm(field,axis=1,keepdims=True),1e-8)

def vest(d,level):
    v,f,j,w,part=[d[k] for k in ('v','f','j','w','parts')]
    field=panels(v,part)
    if level==1:
        x,y,z=v.T
        field=np.maximum(field,np.minimum.reduce([-18-z,y-900,1050-y,148-abs(abs(x)-95)]))
    n=normals(v,f)
    if level>=2:
        # Keep the outline and material of the shoulder covering on the closed torso.
        wear=panels(v[f].mean(1),part[f[:,0]])>0
        d['mat'][wear]='Strap'
        v+=n*(np.clip(field/37,0,1)*8)[:,None]
        return
    # Cut edges only once, even at the boundary between two panels.
    if level in (0,1):
        # Where the cut runs close to an existing point, use that point as the seam.
        # Avoid junctions where more than one edge of the garment would meet.
        near=np.unique(f[abs(field[f])<9])
        for node in near:
            adj=f[np.any(f==node,axis=1)]
            if np.any(field[adj]==0):continue
            u,vv=adj[adj!=node].reshape(-1,2).T
            if np.sum((field[u]>0)!=(field[vv]>0))==2:field[node]=0
    cut=(field[f]>0).sum(1)
    bare=f[cut==0].tolist()
    covered=f[cut==3].tolist()
    knots={}
    def point(a,b):
        if not field[a]:return a
        if not field[b]:return b
        a,b=sorted([a,b])
        if (a,b) not in knots:knots[a,b]=len(v)+len(knots)
        return knots[a,b]
    for tri in f[(cut>0)&(cut<3)]:
        for keep,faces in [(True,covered),(False,bare)]:
            p=[]
            for a,b in zip(tri,np.roll(tri,-1)):
                if (field[a]>0)==keep:p.append(a)
                if (field[b]>0)!=(field[a]>0):p.append(point(a,b))
            p=list(dict.fromkeys(p))
            if len(p)<3:continue
            faces.append(p[:3])
            if len(p)==4:faces.append([p[0],p[2],p[3]])
    i,h=np.array(list(knots)).T
    t=np.clip(field[i]/(field[i]-field[h]),.13,.87)[:,None]
    def blend(q):return np.vstack([q,(1-t)*q[i]+t*q[h]])
    v,n=blend(v),blend(n)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
    weights=np.zeros((len(i),j.max()+1))
    for src,ratio in ((i,1-t),(h,t)):
        np.add.at(weights,(np.arange(len(i))[:,None],j[src]),w[src]*ratio)
    order=np.argsort(-weights)[:,:4]
    j=np.vstack([j,order])
    w=np.vstack([w,np.take_along_axis(weights,order,axis=1)])
    w/=w.sum(1,keepdims=True)
    part=np.append(part,part[i])
    seam=np.r_[np.flatnonzero(field==0),np.arange(len(field),len(v))]
    v[seam]-=n[seam]*2.3
    a,tri=np.unique(np.array(covered).ravel(),return_inverse=True)
    tri=tri.reshape(-1,3)
    edges=np.stack((tri,np.roll(tri,-1,1)),axis=2).reshape(-1,2)
    _,ix,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
    rim=edges[ix[count==1]]
    # The lining is sunk half a millimetre. Every point has a matching skin vertex.
    if level==0:
        l=len(v)
        q=len(a)
        r,s=rim.T
        walls=np.vstack([np.c_[s,r,r+q],np.c_[s,r+q,s+q]])
        suit=np.vstack([tri,tri[:,::-1]+q,walls])+l
        body=np.vstack([bare,covered])
        d['v']=np.vstack([v,v[a]+11.4*n[a],v[a]-.5*n[a]])
        for k,r in [('j',j),('w',w)]:d[k]=np.vstack([r,r[a],r[a]])
        d['parts']=np.append(part,np.repeat('Harness',2*q))
        d['f']=np.vstack([body,suit])
        d['mat']=np.repeat(['Skin','Strap'],[len(body),len(suit)])
        return np.c_[a,np.arange(q)+l+q,np.arange(q)+l],rim
    # At the first reduction and on the detailed source the vest shares its seam with the skin.
    border=np.unique(rim)
    upper=a.copy()
    upper[border]=len(v)+np.arange(len(border))
    src=np.r_[np.arange(len(v)),a[border]]
    v=v[src]
    v[upper]+=n[a]*11.9
    r,s=rim.T
    walls=np.vstack([np.c_[upper[s],upper[r],a[r]],np.c_[upper[s],a[r],a[s]]])
    suit=np.vstack([upper[tri],walls])
    d.update(v=v,j=j[src],w=w[src],parts=part[src],f=np.vstack([bare,suit]),
             mat=np.repeat(['Skin','Strap'],[len(bare),len(suit)]))
    return v[upper[rim]],n[a[rim]]
