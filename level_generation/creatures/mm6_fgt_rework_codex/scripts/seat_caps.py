"""Seat the copper and steel on a shared shoulder frame at their join. Keep the centre collar and scarf on the chest."""
from common import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
import json
sys.path.insert(0,str(ROOT.parents[2]/'tools'))
from merge_head_material import compact
g=Glb(ROOT/'work/before-gait.glb');m=Model(g);n=names(g)
w=m.world(m.sample('Standing',0));palette=w[m.joints]@m.inverse_binds
def labels(v,tri):
    _,inv=np.unique(v.round(5),axis=0,return_inverse=True)
    ed=inv[tri][:,[0,1,1,2,2,0]].reshape(-1,2)
    _,tag=connected_components(coo_matrix((np.ones(len(ed)),ed.T),shape=(inv.max()+1,)*2),directed=False)
    return tag[inv]
body=m.primitives[0];rest=body['positions'];standing=m.skinned_positions(w)[0][0];near=labels(rest,body['triangles'])
targets=[('R',4,3,-1),('L',32,44,1)]
plane={};report={}
for side,plate,cap,sign in targets:
    a=np.unique(standing[near==plate].round(6),axis=0);b=np.unique(standing[near==cap].round(6),axis=0)
    best=1e6
    for slope in np.linspace(-1.6,.5,34):
        for front in np.linspace(-.75,.75,17):
            axis=unit(np.array([sign,slope,front]));av=a@axis;bv=b@axis
            gap=bv.min()-av.max()
            if -gap<best: best=-gap;chosen=axis
    av=a@chosen;bv=b@chosen;cut=(av.max()+bv.min())*.5
    plane[side]=(chosen,cut);report[side]=dict(axis=chosen.tolist(),overlap_mm=best*1000)
print('fitted seams',report,flush=True)
nearest=cKDTree(rest)
for mesh in g.json['meshes']:
    pr=mesh['primitives'][0];at=pr['attributes'];pos=g.accessor(at['POSITION']).astype(float);norm=g.accessor(at['NORMAL']).astype(float)
    face=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    J=g.accessor(at['JOINTS_0']).astype(int);W=g.accessor(at['WEIGHTS_0']).astype(float)
    if 'JOINTS_1' in at:
        J=np.column_stack([J,g.accessor(at['JOINTS_1']).astype(int)]);W=np.column_stack([W,g.accessor(at['WEIGHTS_1'])])
    W/=W.sum(1,keepdims=True)
    old_tf=np.einsum('nk,nkij->nij',W,palette[J])
    xyz=np.einsum('nij,nj->ni',old_tf[:,:3,:3],pos)+old_tf[:,:3,3]
    new_xyz=xyz.copy()
    tag=labels(pos,face);nearest_part=near[nearest.query(pos)[1]];pieces=np.full(len(pos),-1)
    for k in np.unique(tag):
        sel=tag==k;pieces[sel]=np.bincount(nearest_part[sel]).argmax()
    for side,plate,cap,sign in targets:
        axis,cut=plane[side]
        common=np.zeros(len(m.joints))
        for bone,fraction in [('Clavicle',.58),('UpperArm',.36),('Spine2',.06)]:
            j=n['Bip01 Spine2' if bone=='Spine2' else 'Bip01 '+side+' '+bone];common[m.joints.index(j)]=fraction
        for pid,s in [(plate,-1),(cap,1)]:
            ids=np.where(pieces==pid)[0];t=s*(xyz[ids]@axis-cut)
            # A rounded medial edge keeps finite thickness inside each metal shell.
            eps=.005;gap=.0018;revised=gap+eps*np.logaddexp(0,(t-gap)/eps)
            new_xyz[ids]+=(s*(revised-t))[:,None]*axis
            # The entire cap is seated. Only the steel nearest its edge shares that deformation.
            amount=np.ones(len(ids)) if s==1 else np.clip((.107-t)/.043,0,1)
            amount=amount*amount*(3-2*amount)
            for i,factor in zip(ids,amount):
                if not factor:continue
                mix=np.bincount(J[i],weights=W[i],minlength=len(common))*(1-factor)+factor*common
                idx=np.argsort(mix)[-W.shape[1]:][::-1];J[i]=idx;W[i]=mix[idx]/mix[idx].sum()
    tf=np.einsum('nk,nkij->nij',W,palette[J]);P=np.linalg.solve(tf[:,:3,:3],(new_xyz-tf[:,:3,3])[:,:,None])[:,:,0]
    # Transfer the approved continuous shading in the fitted Standing pose. Rotating a normal by each
    # compressed triangle's bind frame made false diagonal creases across otherwise smooth curved steel.
    N=np.linalg.solve(tf[:,:3,:3],np.einsum('nij,nj->ni',old_tf[:,:3,:3],norm)[:,:,None])[:,:,0]
    active=np.isin(pieces,[3,4,32,44])
    P[~active]=pos[~active];N[~active]=norm[~active]
    at['POSITION']=g.append_accessor(P,'VEC3');at['NORMAL']=g.append_accessor(unit(N),'VEC3')
    for offset in range(0,J.shape[1],4):
        key='JOINTS_'+str(offset//4);i=at[key]
        # Joint accessors are u8x4. Preserve their existing view layout where views are shared.
        d=g.json['accessors'][i];assert d['componentType']==5121
        data=np.ascontiguousarray(J[:,offset:offset+4],dtype='u1').tobytes();g.bin+=b'\0'*(-len(g.bin)%4)
        bv=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
        at[key]=len(g.json['accessors']);g.json['accessors'].append(dict(bufferView=bv,componentType=5121,count=len(J),type='VEC4'))
        at['WEIGHTS_'+str(offset//4)]=g.append_accessor(W[:,offset:offset+4],'VEC4')
g.json,g.bin=compact(g.json,g.bin);g.write(ROOT/'work/seated.glb');(ROOT/'work/seat.json').write_text(json.dumps(report,indent=2))
