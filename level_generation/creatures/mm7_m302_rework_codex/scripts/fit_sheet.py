"""Show the rest landmarks against the retained mesh, and check the fitted ABC frames numerically."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
C=P.parent
sys.path.insert(0,str(C/'claude_shared/floor'))
from glb_pose import Model,Glb
def rig(path):
    m=Model(Glb(path));w=m.world({});return m,w,{n['name']:w[i] for i,n in enumerate(m.glb.json['nodes'])}
orig,_,b=rig(P/'work/before_rework/mm7_m302.glb')
new,w,a=rig(P/'export/mm7_m302.glb')
donor,_,d=rig(C/'mm9_peasantdm1_claude/source/mm9_lib/pmaledwarf.glb')
mapping=json.loads((P/'review/donor_fit.json').read_text())['frames']
S=np.diag([-1.,1.,1.])
axes=max(np.degrees(Rotation.from_matrix(a[k][:3,:3].T@S@d[n][:3,:3]@S).magnitude()) for k,n in mapping.items() if k!='Rig')
anchors=max(np.linalg.norm(a[k][:3,3]-b[k][:3,3]) for k in b)
p=new.primitives[0]
rest=new.skinned_positions(w)[0][0]
bind_error=np.linalg.norm(rest-p['positions'],axis=1).max()
print('max landmark delta m',anchors,'max ABC frame error degrees',axes,'max rest skin displacement m',bind_error)
assert anchors<1e-5 and axes<1e-3 and bind_error<1e-5
ratio={}
for side in ('L','R'):
    for path in (('UpperArm','Forearm','Hand'),('Thigh','Calf','Foot')):
        for p1,p2 in zip(path,path[1:]):
            x,y=[f'B_{side}_{part}' for part in (p1,p2)]
            old_len=np.linalg.norm(d[mapping[x]][:3,3]-d[mapping[y]][:3,3])
            new_len=np.linalg.norm(a[x][:3,3]-a[y][:3,3])
            ratio[x]={'donor_m':round(old_len,4),'fit_m':round(new_len,4)}
(P/'review/landmarks.json').write_text(json.dumps({'landmark_delta_m':anchors,'abc_axes_error_deg':axes,'skin_error_m':bind_error,'segments':ratio},indent=2))
im=Image.new('RGB',(1000,620),'#20252a')
dr=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
for v,(axis,title) in enumerate([(0,'Front'),(2,'Side')]):
    def pixels(pos): return (v*500+250+pos[...,axis]*365,555-pos[...,1]*365)
    x,y=pixels(rest)
    for i,j in zip(x,y): dr.point((i,j),fill='#829095')
    for i,par in enumerate(new.parent):
        if i not in new.joints or par not in new.joints or new.glb.json['nodes'][i]['name']=='Sword':continue
        dr.line([pixels(w[par,:3,3]),pixels(w[i,:3,3])],fill='#f8b96d',width=2)
        x,y=pixels(w[i,:3,3]);dr.ellipse((x-2,y-2,x+2,y+2),fill='#ffe4aa')
    dr.text((v*500+22,18),title,font=font,fill='white')
dr.text((22,585),'MM7 mesh and fitted MM9 joint centres, bind pose',font=font,fill='white')
im.save(P/'review/landmarks.png')
