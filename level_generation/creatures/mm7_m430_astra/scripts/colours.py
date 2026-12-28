"""Fixed sample boxes on the two full-size sprite boards, in pixels from the top left."""
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
old=P/'review/stopB/final'
new=P/'review/stopB2'
# Corresponding areas on the native and candidate views.
areas={
    'face front':[(147,42,192,109),(861,41,906,109)],
    'face side':[(157,594,207,656),(894,594,944,656)],
    'hem':[(113,488,243,521),(819,492,949,525)],
    'skirt':[(145,350,207,479),(853,350,915,479)],
    'back':[(137,1240,212,1550),(847,1240,922,1550)]}
def stats(a):
    x=a.astype(float).reshape(-1,3)
    sat=np.ptp(x,axis=1)/np.maximum(x.max(1),1)
    return ('%d/%d/%d'%tuple(np.rint(x.mean(0)))+'  Y %.0f  S %.3f'%(np.median(x@[.299,.587,.114]),np.median(sat)))
a,b=[Image.open(path/'sprite.jpg') for path in [old,new]]
assert a.size==b.size
for label,(original,render) in areas.items():
    print(label, original,render,*(stats(np.array(img.crop(rect))) for img,rect in [(b,original),(a,render),(b,render)]),sep='  |  ')
