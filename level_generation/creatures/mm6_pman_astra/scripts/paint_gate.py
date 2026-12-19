"""Measure the same 30,000 crown pixels in each of the five registered views."""
from pathlib import Path
import numpy as np
import json
from PIL import Image
P=Path(__file__).resolve().parents[1]
s=P/'review/s3'
luma=np.array([.2126,.7152,.0722])

def measure(file):
    im=Image.open(file).convert('RGBA')
    matte=Image.new('RGB',im.size,'#2c3138')
    matte.paste(im,(0,0),im)
    rgb=np.array(matte,float)[160:260,477:777].reshape(-1,3)
    assert len(rgb)==30000
    def hs(c):
        r,g,b=c.T
        hi=c.max(-1)
        delta=np.maximum(1e-8,hi-c.min(-1))
        h=np.where(hi==r,(g-b)/delta,np.where(hi==g,2+(b-r)/delta,4+(r-g)/delta))
        return 60*((h+3)%6-3),100*delta/np.maximum(hi,1)
    c=rgb.mean(0)
    return np.array([c@luma,*hs(c),*np.mean(hs(rgb),axis=1),*c])

out={}
for i in ('06','07','08','10','09'):
    name=f'head_{i}.png'
    src=next((P/'references_hd').glob(i+'*.png'))
    ref,old,new=map(measure,[src,s/'before_fix'/name,P/'work/lit3'/name])
    err=100*(new/ref-1)[:5]
    print(i,ref.round(2),new.round(2),'errors %',err.round(2))
    out[i]=dict(master=ref.tolist(),before=old.tolist(),after=new.tolist(),percent=err.tolist())

assert max(abs(n) for row in out.values() for n in row['percent'])<=5

# The guard has bent arms. Compare both lit and shaded sides over the full
# forearm width to avoid measuring the angle of a single patch.
arms={}
for key,y,x in [('pfem',690,310),('a_front',684,219),('gua',617,180)]:
    strip=np.array(Image.open(P/f'work/lit3/{key}.png'))[y-45:y+45]
    values=[]
    for box in (strip[:,:x],strip[:,-x:]):
        pixels=box[(box[...,3]==255)&(box[...,0]>box[...,1]*1.18),:3]
        assert len(pixels)>4000
        values.append(float(np.median(pixels@luma)))
    arms[key]=values
print(arms)
assert all(f>m>g for f,m,g in zip(*arms.values()))
(P/'review/s4/paint.json').write_text(json.dumps(dict(columns='Y H S meanH meanS R G B',views=out,arm_medians=arms),indent=2))
