from common import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def components(points,tri):
    _,inv=np.unique(points.round(5),axis=0,return_inverse=True)
    f=inv[tri]; labels=connected_components(coo_matrix((np.ones(f.size),(f.ravel(),np.roll(f,1,axis=1).ravel())),shape=(inv.max()+1,)*2),directed=False)[1]
    return labels[inv]
def parts(g,mesh,m):
    p=mesh['primitives'][0];a=p['attributes']
    v=g.accessor(a['POSITION']);tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    ids=g.accessor(a['JOINTS_0']).astype(int); wt=g.accessor(a['WEIGHTS_0'])
    labels=components(v,tri);jn=[g.json['nodes'][i]['name'] for i in m.joints]
    hand=[]
    for i in np.unique(labels):
        pick=np.where(labels==i)[0]; w=wt[pick];top=np.bincount(ids[pick].ravel(),weights=w.ravel(),minlength=len(jn)).argmax()
        if 'Hand' in jn[top] or 'Finger' in jn[top]:
            coords=np.unique(v[pick],axis=0);hand.append((pick,coords,jn[top]))
    return hand
if __name__=='__main__':
    g=Glb(OLD);m=Model(g)
    for k,(pick,coords,bone) in enumerate(parts(g,g.json['meshes'][0],m)):
        print(k,bone,len(coords),coords.mean(axis=0).round(3),coords.min(axis=0).round(3),coords.max(axis=0).round(3))

# Each row traces the three phalanges from knuckle to tip on the welded LOD0 pieces.
DIGITS={'R':[[15,13,12],[10,4,5],[8,2,0],[11,3,1],[9,6,7]],
        'L':[[36,39,40],[38,43,48],[42,47,50],[34,46,49],[41,44,45]]}
def fit_digits(g,m,w,names):
    from scipy.spatial import cKDTree
    from glb_pose import COMPONENTS
    ref=parts(g,g.json['meshes'][0],m)
    assert len(ref)==51
    joint_names=[g.json['nodes'][i]['name'] for i in m.joints]
    points=[]; groups=[]; chains={}
    for side,rows in DIGITS.items():
        for digit,row in enumerate(rows):
            pos=[]
            for seg,k in enumerate(row):
                xyz=ref[k][1]
                upper=xyz[xyz[:,1]>=xyz[:,1].max()-.009]
                lower=xyz[xyz[:,1]<=xyz[:,1].min()+.008]
                start=upper.mean(0) if not pos else (pos[-1]+upper.mean(0))/2
                pos.extend([start,lower.mean(0)])
                name=f'B_{side}_Finger{digit}'+(('.00'+str(seg) if digit==0 and side=='R' else str(seg)) if seg else '')
                assert ref[k][2]==f'B_{side}_Hand'
                w[names[name],:3,3]=start
                points.extend(xyz); groups.extend([joint_names.index(name)]*len(xyz))
            chains[f'{side}{digit}']=np.array(pos).round(5).tolist()
    digits=set(sum((r for s in DIGITS.values() for r in s),[]))
    for k,(_,xyz,bone) in enumerate(ref):
        if k not in digits:
            points.extend(xyz);groups.extend([joint_names.index(bone)]*len(xyz))
    tree=cKDTree(points);groups=np.array(groups)
    for mesh in g.json['meshes']:
        attr=mesh['primitives'][0]['attributes']
        ids=g.accessor(attr['JOINTS_0']).astype(int); wt=g.accessor(attr['WEIGHTS_0'])
        for pick,coords,bone in parts(g,mesh,m):
            nearest=groups[tree.query(coords)[1]]
            j=int(np.bincount(nearest).argmax())
            ids[pick]=[j,0,0,0];wt[pick]=[1,0,0,0]
        for key,data in [('JOINTS_0',ids),('WEIGHTS_0',wt)]:
            acc=g.json['accessors'][attr[key]];v=g.json['bufferViews'][acc['bufferView']]
            dt=np.dtype(COMPONENTS[acc['componentType']])
            arr=np.ndarray(data.shape,dtype=dt,buffer=g.bin,offset=v.get('byteOffset',0)+acc.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*4),dt.itemsize))
            arr[:]=np.rint(data*np.iinfo(dt).max) if acc.get('normalized') else data
            if 'min' in acc:acc['min']=arr.min(0).tolist();acc['max']=arr.max(0).tolist()
    return chains
