"""G1. Compare planted staff, free limb travel and foot paths in the two local sets."""
from inputs import *
from PIL import ImageDraw
from scipy.spatial.transform import Rotation
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
names=['Hips','Spine02','neck','Head']
for side in ('Left','Right'):
    names += [side+j for j in ('Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase')]
peasant=['Pelvis','Spine','Neck','Head']
for side in ('L','R'):
    peasant += [side+'_'+j for j in ('UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0')]
models=[Model(Glb(work/'before_install/mm6_cle.glb')),Model(Glb(P.parent/'mm6_pman_astra/export/mm6_pman_astra.glb'))]
old,other=models
folder=P/'review/s2'
folder.mkdir(exist_ok=True)
data=dict(names=names+['Staff','Socket_Staff_Head','Socket_Palm_R'])
record={}
for role in ('Standing','Walking','Jog','Fidget','Hit','Death','Attack','Cast'):
    sheet=Image.new('RGB',(6*180,2*197),'#20262c')
    draw=ImageDraw.Draw(sheet)
    for row,m in enumerate(models if role not in ('Attack','Cast') else [old,old]):
        labels=[n.get('name') for n in m.glb.json['nodes']]
        inds=[labels.index(k) for k in (data['names'] if m==old else ['B_'+v for v in peasant])]
        dur=float(m.clip_times(role)[-1])
        times=np.linspace(0,dur,round(60*dur)+1)
        def sample(t):return C@m.world(m.sample(role,t) if t!=None else {})[inds,:3,:]
        samples=np.array([sample(t) for t in times])
        if m==old:
            data[role]=samples
            data['rest']=sample(None)
        x=samples[:,:,:,3]
        key=('cleric' if m==old else 'peasant')+' '+role
        record[key]=dict(duration=dur,shoulder_mm=float(abs(x[:,4,2]-x[:,11,2]).max()*1000),
                         ankle_mm=float(np.mean(abs(x[:,9,0]-x[:,16,0]))*1000),
                         wrist_z_max_mm=np.round(x[:,[6,13],2].max(0)*1000,1).tolist())
        for col,f in enumerate(np.linspace(0,len(samples)-1,6).round().astype(int)):
            v=x[f]
            a=np.deg2rad(77 if col>=3 or row==1 and m==old else 16)
            def point(p):
                return (col*180+90+84*(p[0]*np.cos(a)+p[1]*np.sin(a)),row*197+188-84*p[2])
            def line(i,j,w,c):draw.line((point(v[i]),point(v[j])),c,w)
            draw.text((col*180+5,row*197+4),key+'   %.2f'%times[f],fill='white')
            line(0,2,11,'#829ca7')
            line(4,11,6,'#a5bac1')
            line(2,3,7,'#bfae92')
            px,py=point(v[3])
            draw.ellipse((px-7,py-12,px+7,py+4),'#d0c4ac')
            for j,c in [(4,'#ffb07d'),(11,'#90ccff')]:
                line(j,j+1,5,c)
                line(j+1,j+2,4,c)
                line(0,j+3,4,c)
                line(j+3,j+4,6,c)
                line(j+4,j+5,4,c)
                line(j+5,j+6,3,c)
            pole=v[18] if m==old else v[6]
            axis=(v[19]-pole)/np.linalg.norm(v[19]-pole) if m==old else [0,0,1.]
            draw.line((point(pole-1.082*np.array(axis)),point(pole+.52*np.array(axis))),'#ffdf76',2)
    sheet.save(folder/('G1_'+role+'.png'))
(folder/'G1.json').write_text(json.dumps(record,indent=2))
np.savez(work/'old.npz',**data)
