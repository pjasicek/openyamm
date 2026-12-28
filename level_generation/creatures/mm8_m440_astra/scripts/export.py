"""Write the reviewed rig with either inspection colours or baked materials."""
import sys
final='--painted' in sys.argv
from fit import *
from glblib import Glb
if final:
    from fold import weights
    J.append('FrontFold')
    rest['FrontFold']=rest['Front']
    parent['FrontFold']='Front'
palette=json.loads((P/'work/colors.json').read_text())
def build(prop):
    g=Glb.__new__(Glb)
    g.B=bytearray()
    g.d=d=dict(asset={'version':'2.0'},scenes=[{'nodes':[0] if prop else [0,1]}],scene=0,
               nodes=[{'name':'Club' if prop else 'M440','mesh':0}],accessors=[],bufferViews=[],buffers=[{}],meshes=[],materials=[])
    if not prop:
        bind=np.tile(np.eye(4),(len(J),1,1))
        bind[:,:3,3]=A(list(rest.values()))
        # Open up the shoulders for the modelling view without changing any frame.
        for s,side in [(-1,'R'),(1,'L')]:
            k='B_'+side+'_UpperArm'
            r=rz(s*36);o=rest[k]
            for i,name in enumerate(J):
                if name.startswith('B_'+side+'_') and not any(x in name for x in ('Clavicle','Thigh','Calf','Foot','Toe')) or (s<0 and name=='Club'):
                    bind[i,:3,:3]=r
                    bind[i,:3,3]=o+r@(rest[name]-o)
        d['nodes'][0]['skin']=0
        for i,k in enumerate(J):
            m=bind[i] if not parent[k] else np.linalg.inv(bind[J.index(parent[k])])@bind[i]
            node=dict(name=k,translation=m[:3,3].tolist(),rotation=Rot.from_matrix(m[:3,:3]).as_quat().tolist())
            kids=[j+1 for j,x in enumerate(J) if parent[x]==k]
            if kids:node['children']=kids
            d['nodes'].append(node)
        d['skins']=[dict(joints=list(range(1,1+len(J))),skeleton=1,
                     inverseBindMatrices=g.add(np.linalg.inv(bind).transpose(0,2,1),'MAT4'))]
        d['animations']=[]
        for role,t,p,r in clips(bind):
            an=dict(name=role,samplers=[],channels=[])
            d['animations'].append(an)
            def channel(i,path,val):
                an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=i+1,path=path)))
                an['samplers'].append(dict(input=tm,output=g.add(val,'VEC'+str(val.shape[1])),interpolation='LINEAR'))
            tm=g.add(t,'SCALAR',mm=True)
            channel(0,'translation',p[:,0])
            for i,k in enumerate(J):
                if k.startswith('Skirt_'):
                    channel(i,'translation',np.einsum('fji,fj->fi',r[:,0],p[:,i]-p[:,0]))
                    continue
                if role in ('Death','Dead') and k in ('Front','FrontFold'):
                    j=J.index(parent[k])
                    channel(i,'translation',np.einsum('fji,fj->fi',r[:,j],p[:,i]-p[:,j]))
                if k=='FrontFold':continue
                rel=r[:,i] if not parent[k] else r[:,J.index(parent[k])].transpose(0,2,1)@r[:,i]
                q=Rot.from_matrix(rel).as_quat()
                q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
                channel(i,'rotation',q)
            print(role,len(t),t[-1])
        delta=bind.copy()
        delta[:,:3,3]-=(bind[:,:3,:3]@A(list(rest.values()))[:,:,None])[...,0]
    if final:
        from finish import embed,primitives
        layouts=embed(g,prop)
    for k,val in ([] if final else palette.items()):
        color=[(x/255)**2.2 for x in bytes.fromhex(val)]+[1.]
        d['materials'].append(dict(name=k,pbrMetallicRoughness=dict(baseColorFactor=color,metallicFactor=0,roughnessFactor=.67)))
    names=['','_LOD1','_LOD2','_LOD3']
    if not prop:names+=['_Shadow'+x for x in names]
    label='Club' if prop else 'M440'
    for level,suf in enumerate(names):
        data=dict(np.load(P/f'work/{label}{suf}.npz'))
        mesh=dict(name=label+suf,primitives=[])
        if level==0:
            mesh['extras']={'openyamm_lods':[1,2,3]}
            if not prop:mesh['extras']['openyamm_shadow_lods']=[4,5,6,7]
        d['meshes'].append(mesh)
        v,n,j,w=[data[k] for k in ('v','n','j','w')]
        if not prop:
            if final:weights(data,J.index('Front'),J.index('FrontFold'),level)
            m=np.einsum('ij,ijkl->ikl',w,delta[j])
            v=(m[:,:3,:3]@v[:,:,None])[...,0]+m[:,:3,3]
            n=(m[:,:3,:3]@n[:,:,None])[...,0]
        if final and level<4:
            ids=primitives(g,layouts,level,data,v,unit(n),j,w,mesh)
            np.save(P/f'work/{label}{suf}_order.npy',ids)
            continue
        if level>=4:data['mat'][:]='Iron'
        ids=[]
        for mat in np.unique(data['mat']):
            f=data['f'][data['mat']==mat]
            idx,faces=np.unique(f.ravel(),return_inverse=True)
            att=dict(POSITION=g.add(v[idx],'VEC3',mm=True),NORMAL=g.add(unit(n[idx]),'VEC3'))
            if not prop:att.update(JOINTS_0=g.add(j[idx],'VEC4',5123),WEIGHTS_0=g.add(w[idx],'VEC4'))
            mesh['primitives'].append(dict(attributes=att,indices=g.add(faces,'SCALAR',5123),material=len(d['materials'])-1 if final else list(palette).index(mat)))
            ids.extend(idx)
        if level==0:np.save(P/f'work/{label}_order.npy',ids)
    g.write(P/'export'/('mm8_m440_club_astra.glb' if prop else 'mm8_m440.glb'))
build(True)
build(False)
