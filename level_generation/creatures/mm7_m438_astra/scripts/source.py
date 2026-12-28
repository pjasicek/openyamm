"""Sample the local motion library on our asymmetric proxy. Metres, Z up, forward -Y."""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
import sys,json
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=P/'review/stopB'
ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'opus_wave/motion_trace'))
from fk import G
C=np.array([[1,0,0],[0,0,-1],[0,1,0]])
roles='idle walk run cut hit fall cough sprint'.split()
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)
def source(tag,role):
    file,*keys=json.loads((W/'donors.json').read_text())[tag]
    path=ROOT/('assets_source/worlds/mm7/models/mm7_m438.glb' if file=='old' else f'anim_library/rigs/{file}.glb')
    t,bones=G('',path).world(keys[roles.index(role)])
    data={}
    for name,b in bones.items():
        key=name.replace('Bip01 ','').replace('B_','').replace(' ','_')
        data[key]=b[:,:3,3]@C.T
    data['Pelvis']-=0.
    start=data['Pelvis'][0]*[1,1,0]
    floor=min(data[k+'_Toe0'][:,2].min() for k in 'LR')
    return t,{k:v-start-[0,0,floor] for k,v in data.items()}
def sample(tag,role,u):
    t,data=source(tag,role)
    return {k:PchipInterpolator(t/t[-1],v)(u) for k,v in data.items()}
def audition():
    from PIL import Image,ImageDraw
    for role in roles[:-1]:
        tags=['M','Z','O'] if role!='run' else ['M','O']
        if role=='cough':tags.insert(2,'L')
        im=Image.new('RGB',(1410,2*165*len(tags)),'#202631')
        d=ImageDraw.Draw(im)
        for i,tag in enumerate(tags):
            b=sample(tag,role,np.linspace(0,1,10))
            for j in range(10):
                for view in range(2):
                    def xy(x):return (76+141*j+(x[0] if not view else -x[1])*66,150+165*(i*2+view)-66*x[2])
                    def seg(a,b,w,col):d.line([xy(a),xy(b)],col,w)
                    def direct(a,c):return unit(b[c][j]-b[a][j])
                    pp=b['Pelvis'][j]; nc=pp+direct('Pelvis','Neck')*.578
                    seg(pp,nc,19,'#9b9f94')
                    seg(nc,nc+direct('Neck','Head')*.19,12,'#dcdfcc')
                    for s,sg in [('R',-1),('L',1)]:
                        h=pp+[sg*.09,0,0]
                        k=h+.409*direct(s+'_Thigh',s+'_Calf')
                        a=k+.424*direct(s+'_Calf',s+'_Foot')
                        seg(h,k,12,'#918160')
                        seg(k,a,4 if sg<0 else 10,'#eed5b4' if sg<0 else '#918160')
                        seg(a,a+direct(s+'_Foot',s+'_Toe0')*.2,6,'#adad98')
                        sh=nc+.185*direct('R_UpperArm','L_UpperArm')*sg-[0,0,.06]
                        e=sh+.294*direct(s+'_UpperArm',s+'_Forearm')
                        f=direct(s+'_Forearm',s+'_Hand')
                        w=e+(.335 if sg>0 else .108)*f
                        seg(sh,e,9,'#b3b39f');seg(e,w,7,'#c8ccbd' if sg>0 else '#b54740')
                        if sg>0:
                            axis=unit(np.cross([1,0,0],-f))
                            seg(w-.18*axis,w+.28*axis,6,'#e29469')
                    d.text((3,4+165*(i*2+view)),tag+(' side' if view else ' front'),fill='white')
        im.save(D/f'audition_{role}.png')
if __name__=='__main__':
    audition()
    for tag,role in [('M','run'),('Z','walk'),('Z','fall'),('Z','hit'),('L','cough'),('Z','cough')]:
        t,b=source(tag,role)
        print(tag,role,'pelvis,head,L,R ankles (cm)')
        print((np.hstack([b[k] for k in ('Pelvis','Head','L_Foot','R_Foot')])*100).round().astype(int)[::max(1,len(t)//10)])
