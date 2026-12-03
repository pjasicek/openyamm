"""Check rendered tier hue on both halves of all four actual viewer meshes."""
from common import *
from PIL import Image
rows={}
for i,c in enumerate('abc'):
    for l in range(4):
        path=ROOT/'review/shots'/('m178_'+c+'_standing_three-quarter_0.100'+(f'_lod{l}' if l else '')+'.png')
        im=Image.open(path).convert('HSV');a=np.asarray(im).astype(float);w=im.width//2;row={}
        for side,offset in [('before',0),('after',w)]:
            v=a[40:-35,offset+5:offset+w-5];h,s,b=v.transpose(2,0,1)/255.
            active=(s>.32)&(b>.11);h=h[active];count=len(h);assert count>400
            frac=[np.mean((h>.038)&(h<.145)),np.mean((h>.29)&(h<.56)),np.mean((h<.038)|(h>.90))]
            row[side]=dict(surface_pixels=count,hue_fractions=frac,dominant_tier=int(np.argmax(frac)))
            assert np.argmax(frac)==i and frac[i]>.48,(path.name,side,frac)
        rows[c+str(l)]=row
save(ROOT/'review/rendered-tiers.json',rows)
