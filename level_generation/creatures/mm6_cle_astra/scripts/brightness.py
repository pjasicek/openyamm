"""Fixed half-open rectangles in the installed game capture. Luma on 8-bit sRGB."""
from pathlib import Path
import numpy as np,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
im=np.array(Image.open(P/'review/ingame/before/01-close.png').convert('RGB'))
assert im.shape==(900,1600,3)
result={}
for tier,boxes in {
    'A':[(1245,567,1300,603),(1245,518,1276,550),(1257,459,1293,486)],
    'B':[(774,569,826,605),(754,522,785,551),(785,462,814,489)],
    'C':[(289,554,326,589),(273,513,299,537),(304,446,334,472)]}.items():
    result[tier]={}
    for name,(x,y,r,b) in zip(['tunic','bib','face'],boxes):
        sample=im[y:b,x:r]
        lum=sample@[.2126,.7152,.0722]
        row=dict(crop=[x,y,r,b],rgb=sample.mean((0,1)).round(2).tolist(),Y=round(float(lum.mean()),2),sd=round(float(lum.std()),2))
        print(tier,name,row)
        result[tier][name]=row
(P/'review/s3/brightness.json').write_text(json.dumps(result,indent=2))
