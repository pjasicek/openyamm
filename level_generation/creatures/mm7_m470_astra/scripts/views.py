"""Orthographic material studies in bind pose. Also used for the inverse projection."""
from posed import fast
from shape import *
from PIL import Image
O=W/'repaint'
O.mkdir(exist_ok=True)
R=P/'references_repaint'
R.mkdir(exist_ok=True)
mats=A(materials)
tag=A(labels)[tri[:,0]]
pos=verts[:,[0,2,1]]*[.001,-.001,.001]
normal=np.load(W/'normals.npy')[:,[0,2,1]]*[1,-1,1]
palette=clay|dict(Bone=(.64,.634,.59),Crest=(.355,.252,.14),Leather=(.16,.067,.039),Metal=(.23,.235,.25))
col=A([palette[k] for k in mats])
xyz=verts[tri].mean(1)
anatomy=tri.max(1)<len(v)+len(split)
face=np.isin(tag,['Skull','Ear','Teeth','Mane'])|((xyz[:,1]>1416)&(abs(xyz[:,0])<96))
limbs=anatomy&(xyz[:,1]<1460)&(xyz[:,1]>64)&(abs(xyz[:,0])<348)
hands=(xyz[:,1]<996)&(xyz[:,1]>670)&(abs(xyz[:,0])>278)&(anatomy|(mats=='Nail'))
gear=~anatomy&np.isin(mats,['Metal','Leather','Strap','Cord','Seam'])
thumbs=(np.char.endswith(tag,'Digits')|np.char.endswith(tag,'Palm')|np.char.endswith(tag,'Claws'))&(xyz[:,1]>780)
studies={
'thumbs':[(thumbs&(xyz[:,0]*s>0),a*s,e,[.297*s,-.067,.89],.24,736,736) for a,e in [(15,38),(187,-34)] for s in [-1,1]],
'head':[(face,a,0,[0,-.044,1.58],.374,800,800) for a in [0,-90,90,180]],
'body':[(limbs,a,0,[0,0,.758],1.47,1440,740 if a%180==0 else 392) for a in [0,90,180,-90]],
'hands':[(hands&(xyz[:,0]*s>0),a*s,0,[.359*s,-.010,.833],.346,746,540) for a in [90,-90] for s in [-1,1]],
'feet':[((xyz[:,1]<215)&(xyz[:,0]*s>0)&anatomy,a*s,el,[.176*s,-.082,.071],.391,572,572) for a,el in [(60,39),(-90,6)] for s in [-1,1]],
'gear':[(gear&(xyz[:,1]>912),a,8,[0,0,1.19],.895,948,948) for a in [0,180]],
'mane':[(tag=='Mane',a,8,[0,.019,1.52],.53,960,630) for a in [-90,180,90]]}
def layout(name):
    ss=studies[name]
    rows=2 if name in ('head','hands','feet','thumbs') else 1
    cols=len(ss)//rows
    return sum(k[-1] for k in ss[:cols]),rows*ss[0][-2],cols
if __name__=='__main__':
    for name,ss in studies.items():
        w,h,n=layout(name)
        im=Image.new('RGB',(w,h))
        for i,(mask,a,e,p,diam,res,width) in enumerate(ss):
            im0=fast.draw(pos,tri[mask],col[mask],a,e,p,diam,res,ss=2,N=normal)
            left=sum(k[-1] for k in ss[:i%n])
            start=(res-width)//2
            im.paste(Image.fromarray((im0[:,start:start+width]*255).astype('u1')),(left,i//n*res))
        im.save(O/(name+'.png'))
