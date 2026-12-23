"""uvview.py: the two layouts as pictures, coloured per part."""
from pathlib import Path
import numpy as np, raster
from PIL import Image
P=Path(__file__).resolve().parents[1]; o=[]; names=[str(x) for x in np.load(P/'work/frozen/rig.npz')['parts']]; rng=np.random.default_rng(4); c=rng.uniform(70,255,(len(names),3))
for w in ('Head','Body'):
    R=raster.load(w,2048); a=np.zeros((2048,2048,3)); m=R['part']>=0; a[m]=c[R['part'][m]]; px=1/np.maximum(np.linalg.norm(R['dx'],axis=2),1e-9); o.append(Image.fromarray(a.astype('u1')).resize((1100,1100),Image.BOX)); print(w,'use',m.mean().round(3),'texel mm at 2048',{names[i]:round(float(np.median(np.linalg.norm(R['dx'],axis=2)[R['part']==i])*1000),2) for i in np.unique(R['part'][m])})
im=Image.new('RGB',(2210,1100)); im.paste(o[0],(0,0)); im.paste(o[1],(1110,0)); im.save(P/'review/inputs/uv.png')
