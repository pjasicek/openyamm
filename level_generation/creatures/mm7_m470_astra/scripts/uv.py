"""Adapted from m422. Use the same frozen rig indices for the bake and the game."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared'),str(P/'scripts')]
import uv_atlas
shape=np.load(P/'work/claude/frozen.npz')
which=sys.argv[-1]
T_=''
bpy.context.preferences.filepaths.save_version=0
g=dict(v=shape['verts'][:,[0,2,1]]*[.001,-.001,.001], f=shape['tri'], w=shape['skin'], names=shape['names'])
base,g['part']=np.unique(shape['labels'],return_inverse=True)
fp=g['part'][g['f'][:,0]]
hidden=np.load(P/'work/claude/hidden.npy')        # hidden.py: faces that hardly any light reaches
hd=((shape['verts'][g['f'],1].mean(1)>1444)&(base[fp]!='Mane'))|np.isin(base[fp],['Teeth','Skull','Ear'])        # the mane took 40 % of the head atlas and left the face softer than the suit: it lies in the body atlas
FAC={'DETAIL':(('RDigits','LDigits','RClaws','LClaws','RPalm','LPalm'),1.3)}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    vb = base[g['part'][u]]; hid = np.ones(len(g['v']), bool); hid[g['f'][~hidden].ravel()] = False; o.vertex_groups.new(name='IN').add([int(x) for x in np.flatnonzero(hid[u])], 1., 'REPLACE')
    for n, (ps, _) in FAC.items(): o.vertex_groups.new(name=n).add([int(x) for x in np.flatnonzero(np.isin(vb, ps))], 1., 'REPLACE')
    if which == 'Head' and name == which: v = g['v'][u]; o.vertex_groups.new(name='FACE').add([int(x) for x in np.flatnonzero((np.isin(vb, ('Eye',))) | ((vb == 'Skull') & (v[:, 2] > 1.45) & (v[:, 1] < -.055)))], 1., 'REPLACE')
    return o
mine = hd if which == 'Head' else ~hd; o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.8, group_factors={'IN': .45}) if which == 'Head' else dict(head_groups=(), group_factors={**{n: f for n, (_, f) in FAC.items()}, 'IN': .5})
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=2, cut_closed=True, vis_objects=[other], **kw, sparrow_runs=2 if which=="Body" else 4, sparrow_seconds=55 if which=="Body" else 75, sparrow_fill=.71 if which=="Body" else .664)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/claude/{T_}uv_{which}.json').write_text(json.dumps(rep, default=str)); bpy.data.objects.remove(other); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/claude/{T_}uv_{which}.blend'))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = g['f'][fid]; d = np.linalg.norm(g['v'][ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # the corner of the rig face that sits under each corner here
n=(np.load(P/'work/claude/normals.npy')[:,[0,2,1]]*[1,-1,1])[ri]
assert not rep.get('fallbacks'),rep.get('fallbacks')
np.savez(P/f'work/claude/geo_{which}.npz',v=v,f=f,uv=uv[lp],n=n,part=fid,ri=ri,fid=fid)
pv=np.load(P/'work/claude/paint_verts.npy')[:,[0,2,1]]*[.001,-.001,.001]; q_=v.copy(); q_[f]=pv[ri]; np.savez(P/f'work/claude/geo_paint_{which}.npz',v=q_,f=f,uv=uv[lp],n=n,part=fid,ri=ri,fid=fid)        # the same UVs on the shape that the painter saw
print('frozen',which,len(f))
