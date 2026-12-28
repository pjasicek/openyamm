"""Cross-check lit pixels at recorded sites in the three B studies, in sRGB."""
from paint import B,bitmap,Image,np
def samples(label,im,points):
    print(label)
    rgb=np.asarray(im.convert('RGB'))
    for part,(x,y,r) in zip(['forehead','upper arm','belly','between ties'],points):
        patch=rgb[y-r:y+r,x-r:x+r]
        assert patch.shape==(2*r,2*r,3)
        print(part,x,y,r,'p75',*np.rint(np.percentile(patch,75,axis=(0,1))).astype(int))
sprite=bitmap(216,0)
samples('sa0',sprite.crop(sprite.getbbox()),[(35,11,1),(57,45,2),(36,85,3)])
samples('installed',Image.open(B/'game/old_portraits/05-b-body.png'),[(647,81,4),(707,188,6),(649,282,7)])
samples('candidate',Image.open(B/'game/portraits/05-b-body.png'),[(618,98,2),(661,172,3),(640,289,7),(618,250,4)])
