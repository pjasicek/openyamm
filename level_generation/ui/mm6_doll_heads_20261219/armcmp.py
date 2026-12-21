import sys, conform, poses, numpy as np
from PIL import Image
from scipy import ndimage
row=41; pt=conform.original_points(row); names=poses.assets(row)
dirs=sys.argv[2:]; out_path=sys.argv[1]
def comp(layer_of,pose,alpha=False):
    poses.BODY_POINT=pt; points=poses.geometry(row)
    c=Image.new('RGBA',(350,756),(0,0,0,0) if alpha else (52,48,44,255))
    for k in ('bod',)+poses.POSES[pose]:
        c.alpha_composite(layer_of(names[k]),(points[k][0]*2,points[k][1]*2))
    return c
x0,y0,s=100,250,6
cols=[('orig',conform.original)]+[(d,(lambda d: lambda a: Image.open(f'{d}/{a}.png').convert('RGBA'))(d)) for d in dirs]
out=Image.new('RGB',(len(cols)*(80*s+8),3*(80*s+8)),(0,0,0))
for r,p in enumerate('ABC'):
    m=np.asarray(comp(conform.original,p,True))[...,3]>0; edge=m&~ndimage.binary_erosion(m)
    for j,(name,lo) in enumerate(cols):
        a=np.asarray(comp(lo,p).convert('RGB')).copy()
        if j: a[edge]=(255,0,0)
        out.paste(Image.fromarray(a).crop((x0,y0,x0+80,y0+80)).resize((80*s,80*s),Image.NEAREST),(j*(80*s+8),r*(80*s+8)))
out.save(out_path)
