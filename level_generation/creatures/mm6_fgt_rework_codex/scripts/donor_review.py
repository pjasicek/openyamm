"""Orthographic joint and grip paths, with the original attack frames above the donor choices."""
from common import *
from PIL import Image,ImageDraw
import json
native=ROOT.parent/'mm6_fgt/native'
out=Image.new('RGB',(924,855),'#2d343e');draw=ImageDraw.Draw(out)
for i,f in enumerate(sorted(native.glob('fgtatk*0.png'))):
    im=Image.open(f).convert('RGBA'); im.thumbnail((146,158));out.paste(im,(i*154,0),im)
groups=[(DONOR,'Hattack1',.444),(DONOR,'Hattack3',.300),(DONOR,'Hattack2',.346),(ROOT.parent/'mm9_clansoldier_claude/source/true/clan1_true.glb','Hattack1',.32)]
rows={}
for row,(file,clip,impact) in enumerate(groups):
    g=Glb(file); model=Model(g); ns=names(g); duration=max(model.clip_times(clip)); vals=[]
    for col,t in enumerate(np.linspace(0,duration,9)):
        w=model.world(model.sample(clip,t)); root=w[ns['Bip01 Pelvis'],:3,3]
        pos=lambda s:w[ns[s],:3,3]-root
        xy=lambda pt:(col*100+52+int(pt[0]*79),250+169*row-int(pt[1]*79))
        for side,color in [('R','#ffb347'),('L','#96c7dd')]:
            arm=[pos('Bip01 '+side+' '+part) for part in ('Clavicle','UpperArm','Forearm','Hand')]
            draw.line([xy(v) for v in arm],fill=color,width=3)
            hand=arm[-1]
            draw.ellipse([xy(hand)[0]-3,xy(hand)[1]-3,xy(hand)[0]+3,xy(hand)[1]+3],fill=color)
        for part in ('Head','Pelvis'):
            x,y=xy(pos('Bip01 '+part));draw.ellipse((x-5,y-5,x+5,y+5),outline='#a3a3a3')
        vals.append([round(float(t),3),*pos('Bip01 R Hand').round(3),*pos('Bip01 L Hand').round(3)])
    key=file.stem+' '+clip
    draw.text((10,295+169*row),key,fill='white')
    detail=[]
    for t in np.linspace(0,duration,round(duration*240)+1):
        w=model.world(model.sample(clip,t));socket=w[ns['Ybasesword']]
        head=(socket@np.array([0,.385,0,1]))[:3]-w[ns['Bip01 Pelvis'],:3,3]
        detail.append([t,*head,*w[ns['Bip01 R Hand'],:3,3]-w[ns['Bip01 Pelvis'],:3,3]])
    arc=np.array(detail);velocity=np.gradient(arc[:,1:4],arc[:,0],axis=0)
    near=np.argmin(abs(arc[:,0]-impact))
    rows[key]={'wrist_samples_t_Rxyz_Lxyz':vals,'right_sweep_time_s':impact,'mace_head_at_cue':arc[near,1:4].tolist(),
               'mace_velocity_at_cue':velocity[near].tolist(),'mace_ROM_xyz':np.ptp(arc[:,1:4],axis=0).tolist(),
               'right_wrist_ROM_xyz':np.ptp(arc[:,4:],axis=0).tolist(),'mace_arc_txyz':arc[:,:4].round(5).tolist()}
out.save(ROOT/'review/donor.jpg'); (ROOT/'review/gates/donor.json').write_text(json.dumps(rows,indent=2))
