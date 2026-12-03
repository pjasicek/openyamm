"""Re-seat each original MM7 shaft on its own deformed cuirass triangle."""
from review_mesh import *
from scipy.spatial.transform import Rotation
from review_motion import unit,continuous

FLANK='mm7_m398_arrows_flank.glb'

def frame(tri):
    along=unit(tri[1]-tri[0]); n=unit(np.cross(along,tri[2]-tri[0]))
    return np.column_stack([along,np.cross(n,along),n])

def hit_face(tris,origin,direction,mask):
    e=tris[:,1]-tris[:,0]; h=np.cross(direction,tris[:,2]-tris[:,0])
    det=(e*h).sum(1); ok=np.abs(det)>1e-10
    inv=np.divide(1.,det,out=np.zeros_like(det),where=ok)
    offset=origin-tris[:,0]; u=(offset*h).sum(1)*inv; q=np.cross(offset,e)
    v=(q*direction).sum(1)*inv; distance=((tris[:,2]-tris[:,0])*q).sum(1)*inv
    candidates=ok&mask&(u>=0)&(v>=0)&(u+v<=1)&(distance>0)
    if not candidates.any(): raise ValueError('Native shaft misses its cuirass')
    i=np.argmin(np.where(candidates,distance,np.inf))
    return i,np.array([1-u[i]-v[i],u[i],v[i]])

def mount_arrows(g):
    source=Glb(SOURCE/PROPS[1]); original=Glb(EXPORT/PROPS[1]); m=Model(g)
    a,faces=geom(g,g.json['meshes'][0]); pp=m.primitives[0]; tri=pp['triangles']
    bone_names=[n['name'] for n in g.json['nodes']]
    sj=bone_names.index('Arrows')
    names=np.array([bone_names[j] for j in m.joints])
    torso=np.array([s.startswith('Bip01 Spine') or s=='Bip01 Neck' for s in names])
    mask=((torso[a['JOINTS_0']]*a['WEIGHTS_0']).sum(1)>.55)[tri].all(1)
    w0=m.world(m.sample('Standing',0)); stand=m.skinned_positions(w0)[0][0]; rest=m.world({})
    # Only the three plate vertices are needed to follow a mount. Reuse the exact skin palette.
    def posed(face,w):
        skin=w[m.joints]@m.inverse_binds
        blend=np.einsum('vk,vkij->vij',pp['weights'][face],skin[pp['joints'][face]])
        return np.einsum('vij,vj->vi',blend,np.column_stack([pp['positions'][face],np.ones(3)]))[:,:3]
    src,fs=geom(source,source.json['meshes'][0]); groups=components(src['POSITION'],fs)
    states={}
    for anim in g.json['animations']:
        name=anim['name']; end=m.clip_times(name)[-1]
        times=np.unique(np.r_[np.arange(0,end-1e-7,1/48),end])
        states[name]=(times,[m.world(m.sample(name,t)) for t in times])
    receipt={}
    for sign,group,node,file,parent in [(1,5,'Arrows',PROPS[1],'Bip01 Spine3'),(-1,3,'ArrowsFlank',FLANK,'Bip01 Spine1')]:
        shaft=np.unique(src['POSITION'][fs[groups==group].ravel()].round(6),axis=0)
        axis=np.linalg.svd(shaft-shaft.mean(0),full_matrices=False)[2][0]
        axis*=np.sign(axis[0]*sign); proj=shaft@axis
        end=shaft[proj<proj.min()+.015].mean(0)
        forward=w0[sj,:3,:3]@axis
        inner=w0[sj,:3,:3]@end+w0[sj,:3,3]
        fi,bary=hit_face(stand[tri],inner+.30*forward,-forward,mask)
        face=tri[fi]; loc=bary@stand[face]
        nominal=w0[sj,:3,:3].T@(loc-w0[sj,:3,3])
        parent_index=bone_names.index(parent)
        orient=frame(stand[face]).T@w0[sj,:3,:3]
        def transform(w):
            triangle=posed(face,w)
            return w[parent_index,:3,:3].T@(bary@triangle-w[parent_index,:3,3]),w[parent_index,:3,:3].T@frame(triangle)@orient
        t_bind,r_bind=transform(rest)
        if node=='Arrows': ni=sj
        else:
            ni=len(g.json['nodes']); g.json['nodes'].append({'name':node});g.json['nodes'][parent_index].setdefault('children',[]).append(ni)
        g.json['nodes'][ni].update(translation=t_bind.tolist(),rotation=Rotation.from_matrix(r_bind).as_quat().tolist())
        for anim in g.json['animations']:
            allowed=[ch for ch in anim['channels'] if ch['target']['node']!=ni]
            anim['channels']=allowed
            times,worlds=states[anim['name']]
            tr,rr=zip(*[transform(w) for w in worlds])
            ti=g.append_accessor(times,'SCALAR')
            for path,values,kind in [('translation',tr,'VEC3'),('rotation',continuous(Rotation.from_matrix(rr).as_quat()),'VEC4')]:
                anim['channels'].append({'sampler':len(anim['samplers']),'target':dict(node=ni,path=path)})
                anim['samplers'].append(dict(input=ti,output=g.append_accessor(values,kind),interpolation='LINEAR'))
        prop=Glb(EXPORT/PROPS[1]) if sign==1 else Glb(SOURCE/PROPS[1])
        # Both exports take their several LOD shapes from the same signed shader space.
        for level,mesh in enumerate(prop.json['meshes']):
            geo,idx=geom(original,original.json['meshes'][level])
            geo,idx=subset(geo,idx[sign*geo['POSITION'][idx,0].mean(1)>0])
            x=geo['POSITION']
            normal=w0[sj,:3,:3].T@frame(stand[face])[:,2]
            # Trim the concealed shaft at the angle of the steel plate, leaving a 1 mm seating depth.
            base=(x-end)@axis<.035
            amount=((nominal-x[base])@normal)/float(axis@normal)-.001/max(.2,abs(axis@normal))
            x[base]+=amount[:,None]*axis
            x-=nominal
            put(prop,mesh,geo,idx)
        if node!='Arrows':
            for item in [*prop.json['nodes'],*prop.json['meshes']]:
                if item.get('name','').startswith('Arrows'):
                    item['name']=item['name'].replace('Arrows',node,1)
        pack(prop,EXPORT/file)
        receipt[node]=dict(file=file,plate_face=face.tolist(),plate_bary=bary.tolist(),native_original_end=end.tolist(),
                          native_entry=nominal.tolist(),axis=axis.tolist(),stand_embed_m=float((nominal-end)@axis),
                          reference_triangle=pp['positions'][face].tolist(),parent=parent)
    skin=g.json['skins'][0];ib=g.accessor(skin['inverseBindMatrices']).reshape(-1,4,4)
    bind_world=Model(g).world({})
    ib[skin['joints'].index(sj)]=np.linalg.inv(bind_world[sj]).T
    # The far cuirass uses the same baked surface frame as its arrow over the tiny insertion patch.
    flank=len(g.json['nodes'])-1
    assert g.json['nodes'][flank]['name']=='ArrowsFlank'
    skin['joints'].append(flank)
    ib=np.concatenate([ib,np.linalg.inv(bind_world[flank]).T[None]])
    skin['inverseBindMatrices']=g.append_accessor(ib.reshape(-1,16),'MAT4')
    (P/'review/metrics/arrow-anchors.json').write_text(json.dumps(receipt,indent=2)+'\n')
