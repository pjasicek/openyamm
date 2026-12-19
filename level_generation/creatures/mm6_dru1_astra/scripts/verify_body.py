"""Reopen the delivered Blend. Check original animation, textures, UVs and packed mats."""
import bpy,numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
w=p/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'stage3.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Druidess']
me=ob.data
s=np.load(w/'surface.npz')
assert len(me.polygons)==12276 and len(bpy.data.actions)==9
assert len(ob.vertex_groups)==110
assert np.array_equal([a.vertices[:] for a in me.polygons],s['tri'])
assert np.array_equal([v.co[:] for v in me.vertices],s['v'].astype('f'))
uv=np.array([v.uv[:] for v in me.uv_layers.active.data]).reshape(-1,3,2)
for part in ['body','head']:
    a=np.load(w/f'{part}_uv.npz')
    assert np.array_equal(a['uv'].astype('f'),uv[a['which']])
normals=np.array([n.vector[:] for n in me.corner_normals]).reshape(-1,3,3)
v=np.zeros_like(s['v'])
ids=s['tri'][s['tag']=='Hair']
v[ids]=normals[s['tag']=='Hair']
ix=np.load(w/'loft.npz')['grids']
n=v[ix]
angle=np.degrees(np.arccos(np.clip((n[:,1:]*n[:,:-1]).sum(-1),-1,1)))
print('saved adjacent normal changes',angle[:,:,::2].max(),angle.max())
assert angle.max()<25
assert np.max(np.linalg.norm(v[ids]-normals[s['tag']=='Hair'],axis=-1))<.001
for name in ['dru1_a','dru1_b','dru1_c','Druidess_Head']:
    mat=bpy.data.materials[name]
    images=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(images)==(3 if 'Head' in name else 4)
    for image in images:
        assert image.packed_file and image.packed_file.data==(p/'textures'/image.name).read_bytes()
for side in ix:
    front=s['v'][side[:,0]]
    brow=s['v'][s['tri'][s['tag']=='Brow']].reshape(-1,3)
    outer=brow[np.argmax(brow[:,0]*np.sign(front[-1,0]))]
    print('distance to brow end',np.linalg.norm(front-outer,axis=1).min()*1000)
print('Verified packed body and head maps on four materials, UVs, mesh and hair normals')
