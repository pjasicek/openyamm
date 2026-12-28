"""One camera on the centre line. Use the private arena timing for the finished character."""
import os
painted=bool(os.getenv('FINAL'))
if painted:
    from studio import *
else:
    from film import *
from PIL import ImageSequence
t,W=g.world('Attack')
if painted:
    frames=[view('Attack',i,el=11,h=500,width=282,at=[0,0,1.10],size=4.12,persp=2.6) for i in range(len(t))]
else:
    victim(W)
    frames=[Image.fromarray((drawing(W,i,0,11,[0,0,1.10],4.12,592,2,persp=2.6)[:,144:448]*255).astype('uint8')) for i in range(len(t))]
# Sample all poses for a single palette so that the backdrop stays still.
sample=Image.fromarray(np.vstack([np.asarray(fr)[::4,::4] for fr in frames]))
palette=sample.quantize(method=Image.Quantize.MAXCOVERAGE)
for fr in frames:
    x,y,a,b=Image.fromarray(np.any(np.array(fr)!=fr.getpixel((0,0)),axis=2)).getbbox()
    assert x>0 and y>0 and a<fr.width and b<fr.height
frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
impact=80 if painted else 100
ms=np.round(np.minimum(t/.8,1)*impact+np.maximum(0,t-.8)*100)*10
ds=list(np.diff(ms).astype(int))+[200]
dst=O/'approach.gif'
frames[0].save(dst,save_all=True,append_images=frames[1:],loop=0,duration=ds,disposal=2)
with Image.open(dst) as im:
    final=Image.new('RGB',(7*im.width,7*im.height))
    length=0
    assert im.n_frames==49
    for i,fr in enumerate(ImageSequence.Iterator(im)):
        final.paste(fr.convert('RGB'),(i%7*im.width,i//7*im.height))
        if i==24: assert length==impact*10
        length+=fr.info['duration']
    assert length==impact*10+1000
    if painted:
        for i,(a,b) in enumerate([(0,4),(4,7)],1):
            final.crop((0,a*im.height,final.width,b*im.height)).save(O/f'approach{i}.png')
    else:
        final.save(O/'approach.png')
