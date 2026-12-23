"""uvview.py <dir> <out.png>: the layouts of the three sets, triangles coloured by family, density = texels per metre."""
import sys; import numpy as np; from PIL import Image, ImageDraw
from geo import P, G, PT
o=Image.new('RGB',(2400,800),(20,20,20)); rng=np.random.default_rng(3); cols={}
for i,(s,n) in enumerate((('Head',1024),('Body',2048),('Sickle',512))):
    q=np.load(P/sys.argv[1]/f'geo_{s}.npz'); im=Image.new('RGB',(1600,1600),(20,20,20)); d=ImageDraw.Draw(im); uv=q['uv']*[1600,-1600]+[0,1600]; pf=PT[G['part'][q['f'][:,0]]] if s!='Sickle' else np.full(len(uv),'S'); v=q['v']; f=q['f']
    a3=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); u=q['uv']*n; a2=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])); fam=np.array([x.split('.')[0].split('_')[0].split('0')[0] for x in pf])
    for x in np.unique(fam): cols.setdefault(x,tuple(int(c) for c in rng.integers(70,250,3))); m=fam==x; print(s,x,'texels/m',int(np.sqrt(a2[m].sum()/a3[m].sum())),end='; ')
    for t,x in zip(uv,fam): d.polygon([tuple(p) for p in t],fill=cols[x],outline=(0,0,0))
    o.paste(im.resize((800,800),Image.LANCZOS),(i*800,0)); print()
o.save(sys.argv[2])
