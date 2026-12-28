"""Close the cord and retain the bend and tip of each lock and shred on reduced meshes."""
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def orient_shadow(v,f):
    # A thin shred can collapse through its own plane. Reorient whole
    # closed islands before calculating shadow normals.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v)))
    count,labels=connected_components(graph,directed=False)
    for k in np.unique(labels):
        pick=labels[f[:,0]]==k
        if not pick.any():continue
        a,b,c=v[f[pick]].transpose(1,0,2)
        if np.sum(np.cross(a,b)*c)<0:
            e=edges[labels[edges[:,0]]==k]
            if (np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2).all():
                f[pick]=f[pick,::-1]

def face(v,f,m,w):
    # Recut the two eye rims on the decimated brow and cheeks. Reuse the
    # whole perimeter so the sockets are real cavities even on the last LOD.
    from scipy.spatial import Delaunay
    x,y,z=v.T
    patch=((z>1.59)&(z<1.70)&(y<-.10)&(abs(x)<.08))[f].all(1)
    def boundary(t):
        edges=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1)
        e,n=np.unique(edges,axis=0,return_counts=True)
        return e[n==1]
    outer=boundary(f[patch])
    border=np.unique(outer)
    assert np.all(patch[m=='Socket'])
    for j in border:
        if z[j]>1.67:z[j]=1.692-.002*abs(x[j])/.075
        if 1.63<z[j]<1.67 and abs(x[j])>.04:
            x[j]=np.sign(x[j])*(.066 if z[j]>1.64 else .056)
    points=[];kind=[]
    for s in (-1,1):
        for a in np.arange(10)*np.pi/5:
            u=s*.031+.018*np.cos(a)
            points.append([u,-.172+.010*(u/.05)**2,1.655+.018*np.sin(a)])
            kind.append('Socket')
        points.append([s*.031,-.139,1.655])
        kind.append('Socket')
    points.extend([[0,-.179,1.634],[-.011,-.176,1.608],[.011,-.176,1.608],[0,-.158,1.615]])
    kind+=['Nose']*4
    ids=np.r_[border,np.arange(len(points))+len(v)]
    v=np.vstack((v,points))
    w=np.vstack((w,np.tile(w[border[0]],(len(points),1))))
    tri=ids[Delaunay(v[ids][:,[0,2]]).simplices]
    # The low cheek can be concave. Remove the cap outside each boundary edge.
    u,_,h=v[tri].mean(1).T
    inside=np.zeros(len(tri),bool)
    for (a,_,b),(c,_,d) in v[outer]:
        if d!=b:inside^=((b>h)!=(d>h))&(u<a+(c-a)*(h-b)/(d-b))
    tri=tri[inside]
    assert np.array_equal(boundary(tri),outer), (outer,boundary(tri))
    lab=np.full(len(tri),'Skull',dtype=m.dtype)
    for i,name in enumerate(kind):
        if i in (10,21,25):lab[(tri==len(v)-len(points)+i).any(1)]=name
    return v,np.vstack([f[~patch],tri]),np.r_[m[~patch],lab],w

def replace(level,v,f,m,w):
    src=np.load(P/'work/Wight0.npz')
    near,faces,labels,weights=(src[k] for k in ('v','f','m','w'))
    keep=~np.isin(m,['Belt','RTails','LTails'] if level==1 else ['Belt','RTails','LTails','Hair'])

    f,m=f[keep],m[keep]
    def add(l,x,wt,t):
        nonlocal v,f,m,w
        t=np.asarray(t,int)
        a,b,c=x[t].transpose(1,0,2)
        if np.sum(np.cross(a,b)*c)<0:t=t[:,::-1]
        f=np.vstack((f,t+len(v)));v=np.vstack((v,x));w=np.vstack((w,wt))
        m=np.concatenate((m,[l]*len(t)))
    n={1:17,2:11,3:10}[level]
    x=[];t=[]
    for i,a in enumerate(np.arange(n)*np.pi*2/n):
        for j,(r,h) in enumerate([(6,-6),(6,6),(-6,0)]):
            x.append([(157+r)*np.sin(a),-(133+r)*np.cos(a),1042+h+6*np.sin(a)])
            k=3*i+j;b=3*i+(j+1)%3
            t.extend([(k,b,(b+3)%(3*n)),(k,(b+3)%(3*n),(k+3)%(3*n))])
    add('Belt',np.array(x)*.001,np.tile(weights[faces[labels=='Belt'][0,0]],(len(x),1)),t)
    if level>=2:v,f,m,w=face(v,f,m,w)
    if level==3:
        # The collapse reduced each return to a single diagonal, which cuts
        # through the outside during the stab. Keep complete nested rings.
        for side in 'RL':
            mask=np.isin(m,[side+'Cuff',side+'Inside'])
            t=f[mask]
            edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
            _,rev,count=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
            edge=edges[count[rev]==1]
            assert len(edge)==4
            f=f[~mask];m=m[~mask]
            base=np.unique(faces[labels==side+'Cuff']).reshape(-1,18)
            inner=np.unique(faces[labels==side+'Inside']).reshape(-1,18)
            # Follow the same direction as the old seam, starting at its right side.
            start=edge[np.argmax(v[edge[:,0],0]),0]
            prev=[start]
            for i in range(3):prev.append(dict(edge)[prev[-1]])
            sign=1 if side=='R' else -1
            sense=1 if v[prev[1],2]<v[prev[-1],2] else -1
            def sample(row,n):
                return row[(int(side=='L')*9+np.rint(np.arange(n)*18/n).astype(int)*sense*sign)%18]
            # Start at the sleeve side of the border, then turn the lip inward.
            startrow=sample(base[0],4)
            v[prev]=near[startrow]+[0,.015,0]
            w[prev]=weights[startrow]
            for row,amount,mat in [(base[-1],8,'Cuff'),(inner[3],8,'Inside'),(inner[-1],6,'Inside')]:
                ix=sample(row,amount)
                cur=np.arange(len(v),len(v)+amount)
                v=np.vstack((v,near[ix]));w=np.vstack((w,weights[ix]))
                if mat=='Inside' and amount==8:
                    v[cur,1]-=.051
                elif amount==6:v[cur,1]-=.035
                tri=[];i=j=0
                while i<len(prev) or j<amount:
                    a,b=prev[i%len(prev)],cur[j%amount]
                    if (i+1)*amount<=(j+1)*len(prev):
                        i+=1;tri.append((a,prev[i%len(prev)],b))
                    else:
                        j+=1;tri.append((a,cur[j%amount],b))
                prev=cur
                if amount==6:tri.extend([(cur[0],cur[k],cur[k+1]) for k in range(1,5)])
                f=np.vstack([f,tri]);m=np.r_[m,[side+mat]*len(tri)]
        # Keep the three low tongues of the ragged hem in the distant outline.
        for target in [[.36,-.195,0],[-.39,.032,0],[.058,.332,0]]:
            k=np.linalg.norm(v-target,axis=1).argmin()
            assert v[k,2]<.06
            v[k,:2]*=1.18
            v[k,2]=.002
    for name in ['RTails','LTails','Hair']:
        hair=name=='Hair'
        if hair and level==1:continue
        groups=np.unique(faces[labels==name]).reshape(11 if hair else 3,-1,6)
        ids=range(len(groups)) if level<=2 else [0,2,5,8,10] if hair else [0,1]
        for j in ids:
            rings=groups[j]
            # Each cross section uses one common blend to prevent the near-flat
            # triangles from turning inside out when the forearm twists.
            x=[];wt=[];t=[(0,2,1)]
            for r in ([1,5,9] if hair else [0,2,3,4,5] if level==1 else [0,2,4]):
                row=near[rings[r]]
                size=1.38 if level==2 or not hair else 1.86
                if hair:x.extend(row.mean(0)+(row[::2]-row.mean(0))*size)
                else:
                    radius=np.ptp(row[:,0])*.5
                    x.extend(row.mean(0)+[[-radius,0,0],[radius,-.009,0],[.22*radius,.009,0]])
                wt.extend([weights[rings[r]].mean(0)]*3)
            for i in range(len(x)):
                b=i-i%3+(i+1)%3
                if i+3<len(x):t.extend([(i,b,b+3),(i,b+3,i+3)])
                else:t.append((i,b,len(x)))
            x.append(near[rings[-1]].mean(0));wt.append(weights[rings[-1]].mean(0))
            add(name,np.array(x),wt,t)
    return v,f,m,w
