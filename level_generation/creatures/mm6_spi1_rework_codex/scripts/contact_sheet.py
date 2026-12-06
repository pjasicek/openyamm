"""Locate and illustrate the remaining anterior shell contact at the exact intersecting triangle edges."""
from common import *
from surface import *
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import Creature
ref=Creature(OLD);tree=cKDTree(ref.rest)
labels=np.empty(len(ref.rest),object)
for joint,ids in zip(ref.comp_joint,ref.comp_verts):labels[ids]=joint
r=json.loads((P/'review/shared-shoulder-contacts.json').read_text())
m=Model(Glb(P/'work/stage/roots/after/worlds/mm6/models/mm6_spi1.glb'));s=surfaces(m)[0]
_,ix=tree.query(s.xyz);nam=labels[ix][s.tri[:,0]];nodes=[n['name'] for n in m.glb.json['nodes']]
left=s.tri[nam=='Tibia_L1'];right=s.tri[nam=='Femur_L2']
def cuts(a,b):
    found=[]
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    for k in range(3):
        origin=a[:,k];ray=a[:,(k+1)%3]-origin;ab=b[:,1]-b[:,0];ac=b[:,2]-b[:,0]
        h=np.cross(ray,ac);det=dot(ab,h);inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1e-12)
        off=origin-b[:,0];u=inv*dot(off,h);q=np.cross(off,ab);v=inv*dot(ray,q);t=inv*dot(ac,q)
        hit=(abs(det)>1e-12)&(u>0)&(v>0)&(u+v<1)&(t>0)&(t<1)
        if hit.any():found.extend(origin[hit]+t[hit,None]*ray[hit])
    return found
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
image=Image.new('RGB',(960,520),'#303438');draw=ImageDraw.Draw(image);rows={}
for line,c in enumerate(('Run2','Sprint')):
    best=None;measure=[]
    for t in r['after']['shell_pairs'][c]['Tibia_L1/Femur_L2']:
        w=m.world(m.sample(c,t));v=s.skin(w[m.joints]@m.inverse_binds)
        a,b=v[left],v[right];i,j=np.where(((a.max(1)[:,None]>=b.min(1))&(a.min(1)[:,None]<=b.max(1))).all(2))
        pts=np.asarray(cuts(a[i],b[j])+cuts(b[j],a[i]));assert len(pts)
        k=w[nodes.index('Tibia_L1'),:3,3];ank=w[nodes.index('Tarsus_L1'),:3,3]
        axis=(ank-k)/np.linalg.norm(ank-k);along=(pts-k)@axis
        width=np.linalg.norm(pts.max(0)-pts.min(0))
        measure.append(dict(t=t,contact_span_m=width,knee_to_contact_along_tibia_m=[along.min(),along.max()],tibia_length_m=np.linalg.norm(ank-k)))
        if best is None or width>best[0]:best=(width,v,pts,t)
    rows[c]=measure;span,v,pts,t=best
    view=np.array([.85,.30,.6]);view/=np.linalg.norm(view)
    rt=np.cross([0,1,0],view);rt/=np.linalg.norm(rt);up=np.cross(view,rt)
    for k,(center,scale) in enumerate([(np.array([.01,.26,0]),370),(pts.mean(0),2000)]):
        pos=v-center;screen=np.stack((pos@rt,-pos@up),axis=1)*scale+[240,115]
        z=(pos@view)[s.tri].mean(1);mim=Image.new('RGB',(480,227),'#303438');d=ImageDraw.Draw(mim)
        tri=v[s.tri];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        shade=.48+.52*abs(n@view);colors=np.tile([115,110,105],(len(s.tri),1))
        colors[nam=='Tibia_L1']=[75,195,225];colors[nam=='Femur_L2']=[237,154,91]
        for face in np.argsort(z):d.polygon([tuple(pt) for pt in screen[s.tri[face]]],fill=tuple((colors[face]*shade[face]).astype(int)))
        xy=np.c_[(pts-center)@rt,-(pts-center)@up]*scale+[240,115]
        for x,y in xy:d.ellipse((x-2,y-2,x+2,y+2),fill='#ffe778')
        image.paste(mim,(k*480,line*260))
    draw.text((10,line*260+230),f'{c} · {t:.3f} s · anterior left tibia (blue), neighboring femur (orange), shared surface (yellow)',font=font,fill='white')
image.save(P/'review/shared-shoulder.jpg',quality=92);save(P/'review/shared-shoulder-span.json',rows)
