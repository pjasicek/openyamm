"""Blender, PartUV and Sparrow. Work only on approved cages. Freeze separately after measuring."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from geo import Mesh, tri, un
import uv_atlas
src = P/'work'
OUT = src/'tmp'
which = sys.argv[sys.argv.index('--')+1]
if which == 'Gear':
    verts,faces,labels,ids=[],[],[],[]
    for name in ('blade','shield'):
        for label,(v,f,col) in Mesh.load(src/(name+'.npz')).p.items():
            f=tri(f)
            labels += [name+'.'+label]*len(f)
            faces.append(f+sum(map(len,verts)))
            ids.extend([len(verts)]*len(v))
            verts.append(v+[int(name=='shield'),0,0])
    V,F,lab=np.vstack(verts),np.vstack(faces),np.array(labels)
    part=np.array(ids)
    mine=np.ones(len(F),bool)
else:
    g=np.load(src/'rig.npz')
    V,F,part=g['v'],g['f'],g['part']
    lab=g['parts'][part[F[:,0]]].astype('U24')
    c=V[F].mean(1)
    lab[(lab=='Skin') & (c[:,2]>1.425) & (abs(c[:,0])<.115)]='Head'
    mine=np.isin(np.char.partition(lab,'.')[:,0],['Head','Eye','Iris','Pupil','Band','Hair'])==(which=='Head')
fnn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
fu=un(fnn)
lab[(lab=='Loin') & (fnn[:,1]>1.e-8)]='LoinInside'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name==which:
        base=np.char.partition(lab[k],'.')[:,0]
        dens=np.where(np.isin(lab[k],['Cap.Down','Cuff.Down.R','HipFur.Under']),.62,np.where(np.isin(base,['Cap','Cuff','HipFur']),.82,np.where(np.isin(lab[k],['LoinInside']),.5,1.))) if name!='Gear' else np.where(base=='blade',1.,np.where(lab[k]=='shield.Hide',.8,1.))
        if name=='Body':                                   # undersides of feathers and locks: hardly ever seen, half the density
            sec_=np.load(P/'work/form_sec.npz'); names_=[str(x) for x in g['parts']]; side_=np.zeros(len(V))
            for n_ in ('Cap','Cuff.R','HipFur'): v_=np.flatnonzero(g['part']==names_.index(n_)); side_[v_]=sec_['at|'+n_][:,2]
            dens=np.where(side_[F[k]].mean(1)>.6,.5,dens); print('undersides',int((side_[F[k]].mean(1)>.6).sum()))
        op=np.load(src/'exposure_uv.npy')[k]>.08 if name!='Gear' else np.ones(k.sum())
        me.attributes.new('dens','FLOAT','FACE').data.foreach_set('value',dens.astype('f4')); me.attributes.new('open','FLOAT','FACE').data.foreach_set('value',op.astype('f4'))
    if name == 'Head':
        front=np.isin(lab[k],['Eye.L','Eye.R','Iris.L','Iris.R','Pupil.L','Pupil.R']) | ((lab[k]=='Head') & (c[k,1]<-.045) & (c[k,2]>1.48))
        o.vertex_groups.new(name="FACE").add(np.unique(i[front]).tolist(),1.,'REPLACE')
    return o
o=make(which,mine)
others=[make("other",~mine)] if not mine.all() else []
bpy.context.view_layer.objects.active=o
o.select_set(True)
rep=uv_atlas.unwrap(o,size=1024 if which=="Head" else 2048,margin_px=1.6,cut_closed=True,vis_objects=others,
                    head_groups=('FACE',) if which=='Head' else (),head_factor=1.6,weld=0 if which=="Gear" else 1e-5,sparrow_runs=9 if which=='Body' else 3,sparrow_seconds=45)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
pid = np.unique(np.c_[np.round(V * 2e4), part[:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    limit = -.96 if lab[i] in ('blade.Pommel','Skin','Head','Hair','Band','Plate','Plate.Back') else .24
    for k,index in enumerate(ri[r]):
        q=np.array(at[pid[index]])
        normal=un(fnn[q[fu[q]@fu[i]>limit]].sum(0))
        n[r,k]=normal if normal@fu[i]>.02 else fu[i]
assert sorted(fid)==np.flatnonzero(mine).tolist()
assert np.min(np.linalg.norm(n,axis=2))>.99
if which=='Gear':
    V[np.unique(F[np.char.startswith(lab,'shield.')]),0]-=1
# Use the remaining strip width if within 15% (short Sparrow runs).
for axis in range(2):
    extent=np.ptp(uv[:,axis])
    if .858<extent<.985:
        uv[:,axis]=(uv[:,axis]-uv[:,axis].min())*.998/extent+.001
np.savez(OUT/f'geo_{which}.npz',v=V,f=ri,uv=uv[lp],n=n,lab=lab[fid],fid=fid)
