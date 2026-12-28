"""Thickness of limbs against the sprite: runs of the silhouette at equal heights, standing pose, front and right side. Prints mm and per cent. Limit 10 %."""
from boards import *
m=matrices('Standing')[0]; w=scene(m); H=1744.
def runs(row,scale):
    x=np.flatnonzero(np.diff(np.r_[0,row.astype(int),0])); return [(a*scale,(b-a)*scale) for a,b in zip(x[::2],x[1::2]) if (b-a)*scale>12]
def masks(i,az):
    im,ma=native(i); a=np.array(ma)>0; _,idx,_,_=draw(w,az,res=1200,buffers=True,at=(0,0,.87),size=1.84); b=idx>=0; box=Image.fromarray(b).getbbox(); b=b[box[1]:box[3],box[0]:box[2]]; return a,b
LV=dict(front=[('neck',1470),('chin crease',1513),('cheeks',1560),('shoulders',1330),('arm and trunk',1200),('forearm / belly',1040),('cuffs / belly',930),('hands / skirt',830),('skirt',600),('hem',330),('calf',210),('ankle',130),('foot',30)],side=[('neck',1470),('head',1600),('chest',1300),('belly',1040),('belt',930),('skirt',600),('hem',330),('calf',210),('ankle',130),('foot',30)])
out=[]
for view,i,az in (('front',0,0),('side',2,-90)):
    a,b=masks(i,az)
    for name_,z in LV[view]:
        r=[runs(k[int(np.clip((H-z)/H*k.shape[0],0,k.shape[0]-1))],H/k.shape[0]) for k in (a,b)]; same=len(r[0])==len(r[1])
        out.append(f'{view:5s} {name_:16s} z {z:4d}  sprite '+' '.join(f'{x[1]:.0f}' for x in r[0])+'   model '+' '.join(f'{x[1]:.0f}' for x in r[1])+('   '+' '.join(f'{100*(q[1]/p[1]-1):+.0f}%' for p,q in zip(*r)) if same else '   (other number of pieces)'))
print('\n'.join(out)); (A/'thickness.txt').write_text('\n'.join(out)+'\n')
