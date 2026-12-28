"""Sample the local motion library on our ghoul's proxy. Exact keys live in work/."""
from common import *
import json
from PIL import Image,ImageDraw

KEYS=json.loads((W/'keys.json').read_text())
def take(key,t):
    rig,*names=KEYS[key[0]]
    old=rig=='old'
    path='assets_source/worlds/mm7/models/mm7_m470.glb' if old else 'anim_library/rigs/'+rig+'.glb'
    g=G('',ROOT/path)
    mats=channels(g,names[int(key[1:])],t)
    m={k[2:] if old else k[6:].replace(' ','_'):v for k,v in mats.items()
       if k and k.startswith('B_' if old else 'Bip01 ')}
    p={k:v[:,:3,3]*1000 for k,v in m.items()}
    for part in ('UpperArm','Thigh'):
        p[part]=(p['L_'+part]+p['R_'+part])/2
    p['chest']=frame(p['L_UpperArm']-p['R_UpperArm'],p['Neck']-p['Spine1'])
    p['hips']=frame(p['L_Thigh']-p['R_Thigh'],p['Spine']-p['Pelvis'])
    p['skull']=m['Head'][:,:3,:3]
    return p

def audition():
    for k,row in KEYS.items():
        sheet=Image.new('RGB',(1260,152*(len(row)-1)),(37,44,55))
        draw=ImageDraw.Draw(sheet)
        for i in range(len(row)-1):
            key=k+str(i)
            p=take(key,np.linspace(0,1,6))
            pelvis=p['Pelvis']-p['Pelvis'][0]
            trunk=pelvis+500*unit(p['Neck']-p['Pelvis'])
            face=trunk+112*unit(p['Head']-p['Neck'])
            def line(a,b,w,color):
                for f in range(6):
                    for j,axis in enumerate([0,2]):
                        x=(2*f+j)*105+51
                        y=152*i+86
                        pts=[(x+q[f,axis]*.052,y-q[f,1]*.052) for q in (a,b)]
                        draw.line(pts,fill=color,width=w)
                        u,v=pts[-1]
                        draw.ellipse((u-w/2,v-w/2,u+w/2,v+w/2),color)
            line(pelvis,trunk,13,'#ad765a')
            line(trunk,face,10,'ivory')
            line(face,face+75*p['chest'][:,:,2],4,'yellow')
            for side,s in SIDES:
                a=side+'_'
                root=pelvis+s*82*p['hips'][:,:,0]
                knee=root+416*unit(p[a+'Calf']-p[a+'Thigh'])
                foot=knee+410*unit(p[a+'Foot']-p[a+'Calf'])
                shoulder=trunk+s*178*p['chest'][:,:,0]
                elbow=shoulder+262*unit(p[a+'Forearm']-p[a+'UpperArm'])
                wrist=elbow+239*unit(p[a+'Hand']-p[a+'Forearm'])
                col='#6cd2db' if s>0 else '#ffaf48'
                for start,end,width in [(root,knee,7),(knee,foot,5),(trunk,shoulder,7),
                                        (shoulder,elbow,6),(elbow,wrist,5),(wrist,wrist+150*unit(wrist-elbow),4)]:
                    line(start,end,width,col)
            draw.text((3,i*152+1),key,'white')
        sheet.save(OUT/('proxy_'+k+'.png'))
    print('audition complete')
if __name__=='__main__':
    audition()
