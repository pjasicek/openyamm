"""Audit actual static GLB normals and report half-frame clearances separately from bind distances."""
import numpy as np,json,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]
w=p/'work'
out=p/'review/s3b'
sys.path.insert(0,str(p.parent/'claude_shared'))
import texture_quality as quality
s=np.load(w/'surface.npz')
t,v,g=s['tri'],s['v'],s['tag']
d,b=quality.read_glb(w/'head.glb')
prim=d['meshes'][0]['primitives'][0]
A=quality.accessor(d,b,prim['attributes']['NORMAL'])
N=A[quality.accessor(d,b,prim['indices']).astype(int).reshape(-1,3)][:,:,[0,2,1]]*[1,-1,1]
ix=np.load(w/'head_uv.npz')['which']
vn=np.zeros_like(v)
hair=ix[g[ix]=='Hair']
vn[t[hair]]=N[g[ix]=='Hair']
grid=np.load(w/'loft.npz')['grids']
assert np.allclose(vn[t[hair]],N[g[ix]=='Hair'],atol=2e-5)
edges={tuple(sorted(e)) for r in t[hair] for e in zip(r,np.roll(r,1))}
angles=[]
for face in grid:
    for path in face.T:
        assert all(tuple(sorted(e)) in edges for e in zip(path,path[1:]))
    dots=(vn[face[1:]]*vn[face[:-1]]).sum(-1)
    angles.append(np.degrees(np.arccos(dots.min(0))).round(2).tolist())
assert np.max(angles)<25
W=np.load(w/'motion.npz')
head=W['names'].tolist().index('B_Head')
assert np.min(W['weights'][grid,head])==1
hair_vertices=np.unique(t[hair])
assert (W['weights'][hair_vertices[v[hair_vertices,2]>=1.451],head]==1).all()
frozen=np.load(w/'s3a/motion.npz')
for key in W.files:
    if key!='weights':assert np.array_equal(W[key],frozen[key])
coat=np.array(json.loads((w/'sections.json').read_text())['Cloak'])
for k,mm in [('Standing',7),('Attack',148),('Cast',139),('Hit',91)]:
    path=np.load(w/(k+'_skin.npy'),mmap_mode='r')[:,coat[1,-1],1].mean(1)
    assert abs(np.ptp(path)*1000-mm)<.1
    assert np.abs(np.diff(path)).sum()<=2*np.ptp(path)+.0001
assert np.array_equal(np.load(w/'s3a/body_uv.npz')['uv'],np.load(w/'body_uv.npz')['uv'])
lines=['Hair turns, degrees (guides alternate with ridges)',str(angles),'All guide segments welded. Maximum displacement at joins 0 mm.',
       'Clip   samples   hits    front 4 lining nodes mm (min/max)   whole shoulder max mm']
records=json.loads((out/'contacts.json').read_text())
for k,rows in records.items():
    f=np.array([r['front'] for r in rows]).reshape(-1,5)[:,:4]
    hits=sum(bool(r['hits']) for r in rows)
    maxseat=np.max([r['seat'] for r in rows])
    assert not hits and maxseat<15
    lines.append(f'{k:12} {len(rows):4d}   {hits:3d}     {f.min():.2f} / {f.max():.2f}    {maxseat:.2f}')
assert sum(map(len,records.values()))==713
for k in ('Walking','Jog'):
    gap=max(max(r['thigh']) for r in records[k])
    assert gap<=50
    lines.append(f'{k} panel lining max {gap:.2f} mm')
lines.append('Hem travel in mm. Standing 7, Attack 148, Cast 139, Hit 91. No extra swings.')
print(*lines,sep='\n')
(out/'cloth_gate.txt').write_text('\n'.join(lines)+'\n')
