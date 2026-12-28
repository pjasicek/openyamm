"""Only indices changed across the three ACTs belong to the fabric."""
from pathlib import Path
import numpy as np, json
from PIL import Image
P=Path(__file__).resolve().parents[1]
def calculate():
    pals=np.stack([np.fromfile(P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{n}.act','u1',count=768).reshape(256,3) for n in (111,112,113)])
    ix={tuple(rgb):i for i,rgb in enumerate(pals[0])}
    hist=np.zeros(256,int)
    for pic in (P.parent/'mm7_m430/native').glob('m430*.png'):
        a=np.array(Image.open(pic).convert('RGBA'))
        for rgb,n in zip(*np.unique(a[a[:,:,3]>0,:3],axis=0,return_counts=True)):
            if tuple(rgb) in ix:hist[ix[tuple(rgb)]]+=n
    active=np.ptp(pals,0).any(1)
    assert hist[active].sum()>10000
    print('Changed pixels',hist[active].sum(),'of',hist.sum())
    rgb=np.repeat(pals[:,active],hist[active],1)/255.
    ramps=[]
    for i,cloth in enumerate(rgb):
        print(i+111,'native percentiles',np.round(np.percentile(cloth*255,[10,50,90],axis=0)))
        lin=cloth**2.2
        lum=lin@[.2126,.7152,.0722]
        tint=np.median(lin/np.maximum(lum[:,None],.001),0)
        print('tint',tint)
        gain=[.88,2.38,.79][i]
        tint=1+(tint-1)*[.64,.94,.98][i]
        tint/=tint@[.2126,.7152,.0722]
        shades=(np.linspace(.002,.38,16)*gain)[:,None]*tint
        ramps.append(dict(range=[.002,.38],colors=shades.clip(0,1).tolist()))
    return ramps
if __name__=='__main__':(P/'work/ramps.json').write_text(json.dumps(calculate(),indent=1))
