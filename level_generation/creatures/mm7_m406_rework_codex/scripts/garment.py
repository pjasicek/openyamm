"""Fit the lower tabard to the motion of the trousers under it; taper the change into the original belt."""
from common import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
g=Glb(ROOT/'work/painted.glb'); m=Model(g)
for i in [0,4]:
    primitive=g.json['meshes'][i]['primitives'][0]; at=primitive['attributes']
    P=g.accessor(at['POSITION']); F=g.accessor(primitive['indices']).astype(int).reshape(-1,3)
    J=g.accessor(at['JOINTS_0']).astype(int); W=g.accessor(at['WEIGHTS_0'])
    _,inv=np.unique(P.round(5),axis=0,return_inverse=True)
    ed=inv[F][:,[0,1,1,2,2,0]].reshape(-1,2)
    _,comps=connected_components(coo_matrix((np.ones(len(ed)),ed.T),shape=(inv.max()+1,)*2),directed=False)
    label=comps[inv]
    leg=next(k for k in set(label) if P[label==k,1].min()<.005)
    cloth=next(k for k in set(label) if P[label==k,1].min()<.72 and P[label==k,1].max()>1.35)
    target=np.where(label==cloth)[0]
    source=np.where((label==leg)&(P[:,1]>.6))[0]
    unique=np.unique(P[source].round(5),axis=0,return_index=True)[1]; source=source[unique]
    d,ix=cKDTree(P[source]).query(P[target],k=5)
    influence=1/(.003+d)**3; influence/=influence.sum(1,keepdims=True)
    weights=np.zeros((len(P),len(m.joints)))
    np.add.at(weights,(np.arange(len(P))[:,None],J),W)
    orig=weights[target].copy(); nearby=np.einsum('nk,nkj->nj',influence,weights[source[ix]])
    blend=np.clip((.985-P[target,1])/.10,0,1); blend=blend**2*(3-2*blend)
    weights[target]=orig+(nearby-orig)*blend[:,None]
    # The source chest borrowed strong clavicle weights all the way down to the ribs.
    # Return those influences to the rib cage and ease back to the shoulder weights at the armhole.
    names_by_joint=[g.json['nodes'][j]['name'] for j in m.joints]
    low=np.clip((1.37-P[target,1])/.17,0,1); low=low**2*(3-2*low)
    for side in ('L','R'):
        joint=names_by_joint.index('Bip01 '+side+' Clavicle')
        share=weights[target,joint]*low
        weights[target,joint]-=share; weights[target,names_by_joint.index('Bip01 Spine1')]+=share
    nj=J.copy(); nw=W.copy(); ids=np.argsort(weights[target],axis=1)[:,-4:][:,::-1]
    nj[target]=ids; chosen=np.take_along_axis(weights[target],ids,axis=1); nw[target]=chosen/chosen.sum(1,keepdims=True)
    # Add ease to the rear seam over the upper thighs, where the curved cloth grazes the moving trousers.
    x,y,z=P[target].T
    depth=.019*np.exp(-((x-.04)/.13)**4-((y-.82)/.12)**4)*np.clip((-z-.045)/.045,0,1)
    Q=P.copy(); Q[target,2]-=depth
    # Tuck the covered trouser edge behind the front belt during the leading leg's high step.
    xx,yy,zz=P.T
    tuck=.013*np.exp(-((xx-.115)/.065)**4-((yy-.966)/.055)**4)*np.clip((zz-.01)/.035,0,1)
    Q[label==leg,2]-=tuck[label==leg]
    at['POSITION']=g.append_accessor(Q,'VEC3')
    if 'NORMAL' in at:
        N=g.accessor(at['NORMAL']); gradx=4*depth*(x-.04)**3/.13**4; grady=4*depth*(y-.82)**3/.12**4
        N[target,0]-=N[target,2]*gradx; N[target,1]-=N[target,2]*grady
        at['NORMAL']=g.append_accessor(unit(N),'VEC3')
    a=g.json['accessors'][at['JOINTS_0']]; assert a['componentType'] in (5121,5123)
    g.bin+=b'\0'*(-len(g.bin)%4); start=len(g.bin); raw=nj.astype('u1' if a['componentType']==5121 else '<u2').tobytes(); g.bin+=raw
    view=len(g.json['bufferViews']); g.json['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(raw)))
    at['JOINTS_0']=len(g.json['accessors']); g.json['accessors'].append(dict(a,bufferView=view,byteOffset=0))
    at['WEIGHTS_0']=g.append_accessor(nw,'VEC4')
    print(i,len(target),'tabard vertices following the nearest trouser skin')
g.write(ROOT/'work/garment.glb')
