"""Only replace the far heads and their copies in the merged shadow meshes."""
from bake5e import *

def strip(top,bottom):
    i=j=0
    while i+1<len(top) or j+1<len(bottom):
        if (i+.5)/(len(top)-1)<(j+.5)/(len(bottom)-1):
            yield top[i],bottom[j],top[i+1]
            i+=1
        else:
            yield top[i],bottom[j],bottom[j+1]
            j+=1

def face(l,v,wt,host,depth):
    # First and last points of each row become the actual edges of the hairline.
    # Split the adjacent hair triangles so that there are no T junctions.
    shape=[(1584,46,-79),(1571,51,-72),(1558,52,-70),(1546,53,-67),
           (1535,54,-60),(1524,55,-56),(1514,55,-53),(1505,54,-49),
           (1497,52,-44),(1482,48,-35),(1473,44,-31),(1463,39,-28),(1453,35,-26)]
    if l==3:shape=[p for p in shape if p[0] not in (1535,1497,1473)]
    rim=[[-27,-95,1605],[0,-105,1596],[27,-95,1605]]
    rows=[np.arange(offset,offset+3)]
    start=offset+3
    for z,x,y in shape:
        half=7 if l==2 else 5
        if z in (1584,1453):half-=1
        # Reserve columns along the nose as well as over both lateral cheek planes.
        grid=np.linspace(0,1,half+1)**1.17*x
        xx=np.r_[-grid[:0:-1],grid]
        points=np.c_[xx,np.zeros(len(xx)),np.full(len(xx),z)]
        points[:,1]=lookup(depth,points)
        # Compensate for cutting across the curve of the forehead between the two brow rows.
        if l==2 and z in (1571,1558):
            points[:,1]-=.85*np.exp(-.5*(xx/16)**2)
        points[[0,-1],1]=y
        assert (points[:,1]<-12).all()
        rim.extend(points)
        rows.append(np.arange(start,start+len(xx)))
        start+=len(xx)
    # Roll the chin back before it meets the neck instead of stretching it down.
    chin=np.array([[-26,-52,1449],[-18,-77,1448],[-9,-85,1447],[0,-88,1447],
                   [9,-85,1447],[18,-77,1448],[26,-52,1449]])
    rows.append(np.arange(start,start+len(chin)))
    rim.extend(chin)
    v[offset:offset+len(rim)]=rim
    wt[offset:offset+len(rim)]=0
    wt[offset:offset+len(rim),5]=1
    neck=[1087,1081,1077,348,354] if l==2 else [1081,348,354]
    rows.append(np.array(neck))
    skin=[tri for a,b in zip(rows,rows[1:]) for tri in strip(a,b)]
    # Walk clockwise around the missing face, with the old hair and throat to the left.
    old=([765,5193,5195,5197,5199,*neck,264,4772,4770,25,5,0] if l==2 else
         [5193,5197,5199,*neck,264,4770,5,704])
    ring=[r[0] for r in rows[:-1]]+neck+[r[-1] for r in rows[-2::-1]]+[rows[0][1]]
    anchors={k:k for k in neck}
    for key,z,side in [(5193,1571,0),(5197,1514,0),(5199,1482,0),(264,1482,-1),(4770,1546,-1)]:
        anchors[key]=next(r[side] for r in rows if v[r[side],2]==z)
    anchors[5]=rows[0][2]
    if l==2:
        anchors.update({765:rows[0][0],0:rows[0][1],5195:rows[4][0],4772:rows[7][-1],25:rows[1][-1]})
    else:anchors[704]=rows[0][1]
    remap=np.arange(len(v))
    for k,i in anchors.items():remap[k]=i
    base=remap[host].tolist()
    for a,b in zip(old,old[1:]+old[:1]):
        first,last=anchors[a],anchors[b]
        path=(ring*2)[ring.index(first):]
        path=path[:path.index(last)+1]
        if len(path)==2:continue
        row=next(row for row in base if first in row and last in row)
        base.remove(row)
        other,=set(row)-{first,last}
        base.extend([[q,p,other] for p,q in zip(path,path[1:])])
    if l==3:
        # The old crown triangle crossed the new widow's peak. Fan toward the crown instead.
        a,b=rows[0][1:]
        c=rows[1][-1]
        base.remove([b,1439,a])
        base.remove([a,1439,752])
        base.remove([b,c,1439])
        base.extend([[a,b,752],[b,c,752],[c,1439,752]])
        # Bring the other temple forward to the same depth and inset the return behind the jaw.
        v[1439]=v[5110]*[-1,1,1]
        j=anchors[264]
        for tri in base:
            if 5219 in tri and any(i>=offset and v[i,2]<1482 for i in tri):
                tri[tri.index(5219)]=5235
        base.extend([[j,5235,5219],[5235,354,5219]])
    t=np.vstack([base,skin])
    edges=np.c_[t.ravel(),np.roll(t,-1,1).ravel()]
    assert len(np.unique(edges,axis=0))==len(edges)
    assert np.array_equal(np.sort(boundary(t)[:,0]),np.arange(1518,1534))
    return t,len(base),np.array(ring)

def build(g,l,src,edits):
    ref=np.load(bs/f'level{l}.npz')
    v,wt,t=ref['v'],ref['w'],ref['head']
    hp,prev,it=raw(g,l,1)
    host=t[(t<offset).all(1)]
    t,count,ring=face(l,v,wt,host,src[0][0])
    hair=np.isin(t,np.union1d(hairids,ring)).all(1)&(np.arange(len(t))<count)
    # Keep the throat below the jaw on the skin panel and the returns behind it on the locks.
    jaw=(v[t,2].max(1)<=1482)&(v[t,2].min(1)>1430)&(t>=offset).any(1)
    hair&=~(jaw&(abs(v[t,0]).max(1)<42))
    # Retain the old lock rig, including support points at the cuirass.
    orig=np.zeros_like(v)
    orig[ref['head']]=blender(prev['NORMAL'])[it]
    groups=[]
    for is_hair in (False,True):
        ids,ind=np.unique(t[hair==is_hair],return_inverse=True)
        a={}
        skin_data(v,wt,ids,a)
        points=v[ids]
        _,_,_,n,_=src[is_hair]
        if is_hair:
            n0=orig[ids]
            choose=(ids>=offset)
            choose|=ids==5235
            direction=lookup(n,points[choose],True)
            plane=lookup(nd.gaussian_filter(src[0][3],(3.,3.,0)),points[choose])
            n0[choose]=.42*direction+.58*plane
            n0=unit(n0)
        else:
            blur=2.2 if l==2 else 3.5
            n0=unit(lookup(nd.gaussian_filter(n,(blur,blur,0)),points))
            if l==3:
                # The coarse brow ridge catches a bright grazing highlight in profile.
                ridge=np.exp(-.5*((points[:,2]-1558)/20)**2)
                n0[:,0]*=1-.28*ridge
                n0=unit(n0)
            keep=(ids<offset)&(points[:,2]<=1447)
            n0[keep]=orig[ids[keep]]
            # The shared jaw margin rolls away at both sides of the throat.
            jaw=(points[:,2]<1483)&(points[:,2]>1447)&(points[:,1]>-42)
            n0[jaw]=unit(np.c_[points[jaw,0]/35,-np.ones(sum(jaw)),np.full(sum(jaw),-.42)])
        a['NORMAL']=gltf(n0)
        a['TEXCOORD_0']=project_uv(points,is_hair)/256
        shared=(ids>=1518)&(ids<1534)
        if shared.any():
            for i in np.flatnonzero(shared):
                j=it[ref['head']==ids[i]][0]
                for key in ('POSITION','NORMAL','WEIGHTS_0','JOINTS_0'):a[key][i]=prev[key][j]
        groups.append((a,ind.reshape(-1,3)))
    a,f=merge(groups)
    assert (abs(norm(a['NORMAL'],axis=1)-1)<1.e-5).all()
    for i,arr in zip(material_maps(g,hp),maps(src,l)):
        image_edit(g,i,Image.fromarray(np.rint(arr).clip(0,255).astype('B')),edits)
    mesh_edit(g,hp,a,f,edits)
    sp,s,st=raw(g,l+4,0)
    body=st[:-len(it)]
    assert body.max()+1==st[-len(it):].min()
    # Inset the head as in the original shadow LOD. Retain the welded neck ring exactly.
    shadow=a.copy()
    ids=np.concatenate([np.unique(t[hair==flag]) for flag in (False,True)])
    normal=vertex_normals(v,t)
    shadow['POSITION']=a['POSITION']-gltf(normal[ids])*([.004,.007][l-2])
    for i in np.where((ids>=1518)&(ids<1534))[0]:
        shadow['POSITION'][i]=s['POSITION'][st[-len(it):][ref['head']==ids[i]][0]]
    attrs,tris=merge([({k:x[:body.max()+1] for k,x in s.items()},body),(shadow,f)])
    assert len(tris)<=[2700,1600][l-2]
    mesh_edit(g,sp,attrs,tris,edits)
    print('LOD',l,'head',len(f),'total',len(tris),flush=True)

if __name__=='__main__':
    assert sha(target)==sha(v6)==original
    g=Glb(v6)
    src=[surface(g,j) for j in (False,True)]
    edits={}
    for l in (2,3):build(g,l,src,edits)
    replace_views(g,edits)
    g.write(result)
    print(sha(result))
