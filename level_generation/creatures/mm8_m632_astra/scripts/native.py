from pathlib import Path
import numpy as np,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
source=json.loads((P.parent/'mm8_m632/sources.json').read_text())
palettes=np.array([np.frombuffer((repo/k['path']).read_bytes()[:768],np.uint8).reshape(256,3) for k in source['palette_sources'].values()])
def raw(key):
    return np.asarray(Image.open(repo/'assets_legacy/sprites_mm8_monsters_20261019'/source['sources']['m632'+key]['path']))
def sprite(key,tier):
    d=raw(key)
    img=Image.fromarray(np.dstack((palettes[tier][d],(d!=0)*np.uint8(255))))
    return img.crop(img.getbbox())
if __name__=='__main__':
    d=np.bincount(np.hstack([raw('sa'+str(i)).ravel() for i in range(5)]),minlength=256)
    for i in np.flatnonzero(np.ptp(palettes,axis=0).max(1)):
        print(i,d[i],*[bytes(k[i]).hex() for k in palettes])
