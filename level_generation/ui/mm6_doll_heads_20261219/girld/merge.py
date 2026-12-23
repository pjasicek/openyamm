import sys; sys.path.insert(0,'.')
from pathlib import Path
import shutil
import numpy as np
from PIL import Image
from merge_head import qwen_layer
w=Path('work/girld_orig'); (w/'head').mkdir(exist_ok=True); (w/'poses').mkdir(exist_ok=True)
for f in (w/'base').glob('*.png'): shutil.copy2(f, w/'head')
o=np.asarray(Image.open(w/'base/grldbod.png')).astype(float)
h=np.asarray(qwen_layer(str(w/'qwen_head.png'), o.shape[1], 300)).astype(float)
u=np.zeros_like(o); u[:300]=h
# the plait ends at row ~250: blend below it, only near the neck and chest; the outline stays the original's
t=np.clip((np.arange(o.shape[0])-262)/12,0,1)[:,None,None]
pm=lambda v: np.dstack([v[...,:3]*v[...,3:]/255,v[...,3:]])
m=pm(u)*(1-t)+pm(o)*t; a=m[...,3:]
r=np.dstack([m[...,:3]*255/np.maximum(a,1e-6),a]); r[a[...,0]<1]=0
Image.fromarray(r.round().clip(0,255).astype(np.uint8),'RGBA').save(w/'head/grldbod.png')
