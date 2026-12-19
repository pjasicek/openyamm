"""Only garment topology assigns a tier. Preserve that division through the gutters."""
from texels import *
from PIL import Image
import json
W=P/'work'
s=json.loads((W/'sections.json').read_text())
def regions(part):
    a=np.load(W/f'{part}_uv.npz')
    tag=a['tags']
    tri=np.load(W/('bound_sword.npz' if part=='sword' else 'bound.npz'))['tri'][a['which']]
    region=np.zeros(len(tag),np.uint8)
    def within(piece):
        i,j=s[piece]
        return (tri.min(1)>=i)&(tri.max(1)<j)
    if part=='body':
        region[within('panels')|(tag=='Tunic')]=2
        region[(within('back')|within('shoulders'))&(tag!='Cord')]=1
        region[tag=='Sash']=3
        region[tag=='Gem']=4
        assert np.all(region[np.isin(tag,['Lining','Cape','Panel','Mantle'])]>0)
        assert not region[~np.isin(tag,['Mantle','Cape','Lining','Return','Panel','Tunic','Sash','Gem'])].any()
        assert set(region)==set(range(5))
    if part=='sword':region[tag=='Grip']=3
    return region

def armhole(tags,face,xyz):
    x,y,z=xyz.transpose(2,0,1)
    chest=np.isin(tags,['Tunic','Sleeve'])[face]&(z>1200)
    # A U around the sleeve root, easing around the underarm into the side of the trunk.
    seam=137+.00155*(z-1315)**2-14*np.exp(-((z-1310)/58)**2)+.0023*(y-12)**2
    return chest,seam-abs(x)

def channels(part,face,xyz):
    values=regions(part)[face]
    if part=='body':
        chest,d=armhole(np.load(W/'body_uv.npz')['tags'],face,xyz)
        values[chest]=2*(d[chest]>=0)
        # The braid is set 1.5 mm inside each edge of the slung belt.
        values[(values==3)&(abs(belt_height(xyz))>=17.25)]=0
    return values

def belt_height(xyz):
    x,y,z=xyz.transpose(2,0,1)
    return z+35*x/(157+3.15*(1038-z)/35)-1017.5

if __name__=='__main__':
    assert (W/'uv.sha256').is_file()
    for part in ('head','body','sword'):
        size=2048 if part=='body' else 1024
        face,xyz,inside=sample(part,size)
        ids=regions(part)
        print(part,np.bincount(ids),np.bincount(ids[face[inside]]))
        if not ids.any():continue
        values=channels(part,face,xyz)
        mask=np.uint8(values[:,:,None]==np.arange(1,5))*255
        assert (mask.sum(-1)<=255).all()
        Image.fromarray(mask).save(P/f'textures/{part}_mask.png')
        key=np.array([[69,66,63],[123,186,225],[242,159,83],[183,129,231],[40,246,170]],'uint8')
        Image.fromarray(key[values]*inside[:,:,None]).save(P/f'review/s3/{part}_regions.png')
