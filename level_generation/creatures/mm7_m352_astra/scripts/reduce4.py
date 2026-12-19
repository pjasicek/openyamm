"""Use the house LOD builder with a locked neck seam and hand protection."""
from pathlib import Path
import numpy as np,sys
import pymeshlab
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work/s4'
def splice(points,original,boot):
    # Leave every triangle above the ankle as accepted. Join each old trouser
    # boundary to its intact new inner cuff in angular order around the shin.
    below=points[original,1].min(1)<.155
    def loops(faces):
        links={(a,b) for t in faces for a,b in zip(t,np.roll(t,-1))}
        return {a:b for a,b in links if (b,a) not in links}
    upper,lower=loops(original[below]),loops(boot)
    assert len(upper)==17 and len(lower)==28
    join=[]
    for side in (-1,1):
        steps=[]
        for i,loop in enumerate([upper,lower]):
            for a,b in loop.items():
                if side*points[a,0]<=0:continue
                x,_,z=(points[a]+points[b])/2
                # The two upper points on the outside of the right ankle are almost vertical.
                angle=np.arctan2(z+.052,x-.142*side)
                if i==0 and side==1 and -.4<angle<-.18:angle-=.28
                steps.append((angle,i,a,b))
        steps.sort()
        cursor=[next(a for _,i,a,b in steps if i==j) for j in (0,1)]
        for angle,i,a,b in steps:
            assert cursor[i]==a
            join.append([a,b,cursor[1]] if i==0 else [b,a,cursor[0]])
            cursor[i]=b
    return np.vstack([original[~below],join,boot])

def simplify(points,faces,target,curvature_weight=0,lock=True):
    # Keep all 44 domes at the near switch and leave their paint at the two far switches.
    body=points[:,1].min()<.1
    near=target>2100 if body else target>1400
    fixed=faces[:0]
    if body:
        faces_all=faces
        part=tags[~head]
        is_stud=part=='Brass'
        turn=faces[part=='Turn']
        lining=faces[(part=='Lining')&(points[faces,1].max(1)<.2)]
        belt_vertices=np.unique(faces[np.isin(part,['Belt','Steel'])])
        studs=faces[is_stud].reshape(44,12,3)
        cuffs=np.unique(faces[tags[~head]=='Cuff'])
        hands=np.unique(faces[tags[~head]=='Hand'])
        faces=faces[~is_stud]
        if near:
            fixed=studs.reshape(-1,3)
        else:
            # Close each integrated rim with its own winding before simplifying the surrounding cloth.
            caps=[]
            for stud in studs:
                links={(a,b) for t in stud for a,b in zip(t,np.roll(t,-1))}
                rim={a:b for a,b in links if (b,a) not in links}
                assert len(rim)==6
                row=[min(rim)]
                for _ in range(5):row.append(rim[row[-1]])
                caps.extend([row[0],row[i],row[i+1]] for i in range(1,5))
            # The holes are subpixel now. Retain the pointed strap and close both openings.
            holes=(tags[~head][~is_stud]=='Hole')
            for hole in faces[holes].reshape(4,12,3):
                links={(a,b) for t in hole for a,b in zip(t,np.roll(t,-1))}
                rim={a:b for a,b in links if (b,a) not in links}
                assert len(rim)==12
                while rim:
                    row=[min(rim)]
                    for _ in range(5):row.append(rim.pop(row[-1]))
                    assert rim.pop(row[-1])==row[0]
                    caps.extend([row[0],row[i],row[i+1]] for i in range(1,5))
            # Keep the outer quad of each tab as an open boundary during simplification.
            hem=(tags[~head][~is_stud]=='Skirt')&(points[faces,1].min(1)<.70)
            assert hem.sum()==32
            fixed=faces[hem]
            faces=np.vstack((faces[~(holes|hem)],caps))
        if near and lock:
            upper=simplify(points,faces_all,3000,lock=False)
            boots=np.unique(faces_all[np.isin(part,['Sole','Shoe','Turn','Lining'])&(points[faces_all,1].max(1)<.30)])
            original_points=points
            target=3126
        if target>1000 and lock:
            # Both rings and every connecting triangle stay intact at the trouser turn.
            foot=points[faces,1].max(1)<.20
            ends=np.unique(np.vstack([turn,lining]))
            rim=foot&np.isin(faces,ends).all(1)
            assert rim.sum()==124
            if not near:
                # The landing flexes three rows of trouser folds over the rim.
                trousers=faces_all[part=='Trousers']
                lower=np.unique(lining)
                for _ in range(3):
                    lower=np.unique(trousers[np.isin(trousers,lower).any(1)])
                rim|=np.isin(faces,lower).all(1)
            fixed=np.vstack((fixed,faces[rim]))
            faces=faces[~rim]
        elif not near:
            # Replace the inset, studs and frame with a closed leather strip for the painted buckle.
            cut=np.isin(faces,belt_vertices).all(1)
            # Keep the bevels which join the belt to the shirt and skirt.
            height=points[faces,1]
            cut&=(height.min(1)>.988)&(height.max(1)<1.0281)
            faces=faces[~cut]
            rings=[]
            for height in (.989,1.028):
                ids=belt_vertices[np.abs(points[belt_vertices,1]-height)<.00001]
                assert len(ids)==32
                angle=np.arctan2(points[ids,0],points[ids,2]-.0115)
                rings.append(ids[np.argsort(angle)])
            bottom,top=rings
            corners=[]
            for j in range(32):
                corners.extend([[top[j-1],bottom[j-1],bottom[j]],[top[j-1],bottom[j],top[j]]])
            fixed=np.vstack((fixed,corners))
    used,local=np.unique(faces,return_inverse=True)
    faces=local.reshape(-1,3)
    points=points[used]
    x,y,z=points.T
    if body:
        cuff=np.isin(used,cuffs)
        buckle=(abs(x)<.027)&(z>.126)&(y>.985)&(y<1.03)
        wrist=np.isin(used,hands)
        belt=(abs(x)<.146)&(y>.986)&(y<1.03)
        q=np.select([buckle,cuff,wrist,belt,y<.141],([95.,33.,36.,11.,4.] if near else
                    [23.,22.,24.,7.,3.] if target>1000 else [8.,7.,11.,4.,2.]),1.)
    else:
        eyes=(z>.058)&(y>1.528)&(y<1.56)&(abs(x)<.049)
        q=np.select([eyes,z>.044,y>1.622],[210.,38.,3.],1.)
        if 400<target<1000:
            q[eyes]=650.
            q[(abs(x)<.027)&(z>.09)&(abs(y-1.474)<.009)]=230.
            q[y>1.644]=80.
        if target<400:q[y>1.644]=80.
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target)-len(fixed),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=True)
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    reduced=np.vstack((fixed,used[result]))
    if body and near and lock:
        reduced=splice(original_points,upper,reduced[np.isin(reduced,boots).all(1)])
        assert len(reduced)==3126
    return reduced

mesh=np.load(P/'work/bound.npz')
tags=mesh['tag']
head=mesh['head']
assert sum(tags=='Brass')==528
lod.collapse=simplify
original=lod.decimate_primitive
def reduce(doc,binary,p,level,weight):
    n=len(lod.source_faces(doc,binary,p))
    target={6606:[3000,1330,710],5394:[1500,570,290]}[n][int(level)-1]
    return original(doc,binary,p,target/n,weight)
lod.decimate_primitive=reduce
subset=lod.subset_primitive
def smooth_far(doc,binary,p,corners,added):
    q=subset(doc,binary,p,corners,added)
    count=corners.size//3
    if count not in (1330,710,570,290):return q
    # The simplified coat spans several LOD0 hard edges. Share one area-weighted
    # normal across the split UV corners at each retained point of the coat.
    attr=q['attributes']
    v=lod.floats(doc,binary,attr['POSITION'])
    t=lod.source_faces(doc,binary,q)
    keys,index=np.unique(v,axis=0,return_inverse=True)
    index=index.ravel()
    face=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    smooth=np.zeros_like(keys)
    for col in t.T:np.add.at(smooth,index[col],face)
    smooth/=np.maximum(1e-12,np.linalg.norm(smooth,axis=1,keepdims=True))
    ac=doc['accessors'][attr['NORMAL']]
    offset=doc['bufferViews'][ac['bufferView']].get('byteOffset',0)+ac.get('byteOffset',0)
    normal=np.frombuffer(binary,dtype='<f4',count=len(v)*3,offset=offset).reshape(-1,3)
    if count in (570,290):
        # A collapsed eyelid should shade like the surrounding socket.
        x,h,z=v.T
        eye=(z>.058)&(h>1.515)&(h<1.574)&(abs(x)<.055)
        roundness=np.stack([x/.092,(h-1.534)/.17,np.ones_like(z)],1)
        roundness/=np.linalg.norm(roundness,axis=1,keepdims=True)
        assert eye.any()
        normal[eye]=roundness[eye]
        return q
    coat=(v[:,1]>.73)&(v[:,1]<1.428)&(abs(v[:,0])<.245)
    if count==1330:
        coat=(v[:,1]>1.09)&(v[:,1]<1.395)&(abs(v[:,0])<.263)
    assert coat.sum()>50 and np.all(np.linalg.norm(smooth[index[coat]],axis=1)>.999)
    normal[coat]=smooth[index[coat]]
    return q
lod.subset_primitive=smooth_far
sys.argv=['build_lods.py',str(w/'tiers.glb'),'M352',str(w/'reduced.glb'),'1:1,2:2,3:3']
lod.main()
