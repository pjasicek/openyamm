"""Final diffuse balance in the same game light as the Stage 4 close shots."""
from grade import P,work,data,band,ramp01,scale,nd,np,Image,sample,gf

def grade(part):
    file=f'{part}_basecolor.png'
    color=np.array(Image.open(work/'s5/primer'/file),'f')
    tri,xyz,inside=sample(part,len(color))
    names,ids=np.unique(data['tag'],return_inverse=True)
    tag=ids[np.load(work/f'{part}_uv.npz')['which'][tri]]
    def region(words):return np.isin(names,words.split())[tag]
    dye=np.array(Image.open(P/f'textures/graded/{part}_mask.png'))
    if part=='head':
        # Recover reflected light on the temple locks and let the crown stay pale.
        x,y,z=xyz.transpose(2,0,1)
        u=abs(x)
        hair=ramp01(dye[:,:,1].astype('f'),25,225)*~region('Brow')
        side=ramp01(u,36,63)*ramp01(z,1480,1550)*ramp01(z,1665,1603)
        color+=(hair*(4+side*14))[:,:,None]
        # Gentle falloff through the jaw and neck on both sides.
        skin=region('Face Neck Ear')*(1-hair)
        throat=ramp01(z,1528,1496)*ramp01(z,1388,1430)
        color+=(skin*throat)[:,:,None]*[10,4,-3]
        chin=band(z,1504,22)*ramp01(-y,71,104)
        color+=(skin*chin)[:,:,None]*[5,1,-2]
        color+=(skin*band(z,1559,23)*ramp01(u,17,40))[:,:,None]*[7,1,-5]
        color+=(skin*region('Ear'))[:,:,None]*8
    else:
        # Keep the dyed wool quiet through the steepest part of the grey ramp.
        k=region('Skirt')&nd.binary_erosion(dye[:,:,0]>128,iterations=3)
        side=ramp01(abs(xyz[k,0]),101,164)
        color[k]+=(.075+.165*side[:,None])*(nd.gaussian_filter(color,(1.8,1.8,0))[k]-color[k])
    assert np.isfinite(color).all()
    Image.fromarray(gf.pad(scale(color),inside)).save(P/'textures/s5'/file)

for part in ['head','body']:grade(part)
