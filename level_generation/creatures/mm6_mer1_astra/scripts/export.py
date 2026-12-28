"""Pre-UV colour study. Blender positions are in mm. glTF uses metres and Y up."""
from parts import *
from scipy.spatial import cKDTree
import rast
import accepted,os
ONLY0=os.environ.get('ONLY0')=='1'  # near model alone: far levels are built once, after the final review

out=P/'export'
out.mkdir(exist_ok=True)
A.mkdir(parents=True,exist_ok=True)
lods=None if ONLY0 else np.load(P/'work/levels.npz')

def fill(v,f,color):
    rgb=np.zeros_like(v,dtype=float)
    np.add.at(rgb,f.ravel(),np.repeat([palette[c] for c in color],3,0))
    return rgb/np.bincount(f.ravel())[:,None]
def make(body):
    g=Glb.__new__(Glb)
    g.B=bytearray()
    roots=[i for i,k in enumerate(names) if par[k] is None]
    assert len(roots)==1 and names[roots[0]]=='Pelvis'
    root=roots[0] if body else 0
    label='Merchant' if body else 'Club'
    material=dict(name='Block colours',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.85))
    g.d=dict(asset=dict(version='2.0'),accessors=[],bufferViews=[],buffers=[{}],materials=[material],
             scenes=[dict(nodes=[root,len(names)] if body else [0])],scene=0,nodes=[],meshes=[])
    base,faces,color=(V,F,cl) if body else (B,D,bc)
    rgb=fill(base,faces,color)
    if body:
        assert np.allclose(W.sum(1),1)
    for i in range(1 if ONLY0 else 8 if body else 4):
        if i:
            key=('body' if body else 'club')+str(i)
            v,f=lods[key+'v'],lods[key+'f']
            # Keep each collapsed vertex on its own skin. A global nearest
            # search can sew a neck to the collar when their surfaces touch.
            region=lods[key+'region']
            source=np.concatenate([np.repeat(k,len(vs)) for k,vs,*_ in (parts[:-1] if body else parts[-1:])])
            nearest=np.empty(len(v),int)
            for k in np.unique(region):
                group=np.flatnonzero(source==k)
                nearest[region==k]=group[cKDTree(base[group]).query(v[region==k])[1]]
            assert np.array_equal(source[nearest],region)
        else:
            v,f,nearest=base,faces,np.arange(len(base))
        if body and i==3:
            # Four corners survive at the hidden end on the coarsest mesh. Inset them
            # along their radii to stay inside the corresponding coarse sleeve.
            for b in ('L_','R_'):
                cap=(region==b+'Palm')&(v[:,2]>980)
                axis=unit(pos[b+'Forearm']-pos[b+'Hand'])
                delta=v[cap]-pos[b+'Hand']
                v[cap]-=.66*(delta-(delta@axis)[:,None]*axis)
        n=rast.vnorm(v,f)
        attrs=dict(POSITION=g.add(v@C*.001,'VEC3',mm=True),NORMAL=g.add(n@C,'VEC3'),
                   COLOR_0=g.add(rgb[nearest]**2.2,'VEC3'))
        if body:
            joints,weights=J[nearest],W[nearest]
            if i:
                palms=np.char.endswith(region,'Palm')|(region=='Doublet')
                hand=lods[key+'hands']
                idx=np.argsort(-hand,axis=1)[:,:4]
                wt=np.take_along_axis(hand,idx,axis=1)
                assert wt.sum(1).min()>.5
                joints[palms]=idx
                weights[palms]=wt/wt.sum(1,keepdims=True)
            attrs.update(JOINTS_0=g.add(joints,'VEC4',5121),WEIGHTS_0=g.add(weights,'VEC4'))
        prim=dict(attributes=attrs,indices=g.add(f.reshape(-1,1),'SCALAR',5123),material=0)
        suffix=('' if i==0 else f'_LOD{i}') if i<4 else f'_Shadow{i-4}'
        g.d['meshes'].append(dict(name=label+suffix,primitives=[prim]))
    extras=dict(openyamm_lods=[1,2,3])
    if body:extras['openyamm_shadow_lods']=[4,5,6,7]
    if not ONLY0:g.d['meshes'][0]['extras']=extras
    if not body:
        g.d['nodes'].append(dict(name=label,mesh=0))
        g.write(out/'mm6_mer1_club_astra.glb')
        return
    ib=np.tile(np.eye(4),(len(names),1,1))
    for i,k in enumerate(names):
        p0=pos[par[k]] if par[k] else np.zeros(3)
        node=dict(name=name(k),translation=((pos[k]-p0)@C*.001).tolist())
        kids=[a for a,s in enumerate(names) if par[s]==k]
        if kids:node['children']=kids
        g.d['nodes'].append(node)
        ib[i,3,:3]=-pos[k]@C*.001
    g.d['nodes'].append(dict(name=label,mesh=0,skin=0))
    g.d['skins']=[dict(skeleton=root,joints=list(range(len(names))),inverseBindMatrices=g.add(ib,'MAT4'))]
    g.d['animations']=[]
    accepted.reuse(g)
    g.write(out/'mm6_mer1.glb')

if __name__=='__main__':
    make(False)
    make(True)
