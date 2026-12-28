"""Sample the local rigs on a tapering shroud proxy. Keep only the motion in the scratch directory."""
from pathlib import Path
import numpy as np
from fk import G
from PIL import Image,ImageDraw
import json
P=Path(__file__).resolve().parents[1]
R=P.parents[2]
roles=json.loads((P/'work/keys.json').read_text())
def sample(rig,clip):
    g=G('',R/('anim_library/rigs/'+rig+'.glb' if rig!='old' else 'assets_source/worlds/mm7/models/mm7_m430.glb'))
    t,w=g.world(clip)
    def xyz(k):return w[k][:,:3,3][:,[0,2,1]]*[1,-1,1]
    if rig.startswith('mm9'):
        names=['XCENTER','Xspine2','Xhead']+['Z'+n+s for s in ('01','') for n in ('armpiv','arm','hand')]
    else:
        def name(n): return 'B_'+n.replace(' ','_') if rig=='old' else 'Bip01 '+n
        names=list(map(name,['Pelvis','Spine2' if rig=='old' else 'Spine3','Head']+[s+' '+n for s in 'RL' for n in ('UpperArm','Forearm','Hand')]))
    x=np.stack([xyz(n) for n in names],1)
    x=x-x[0,0]
    x*=.54/np.linalg.norm(x[0,2]-x[0,0])
    x+=[0,0,1.02]
    return np.c_[t/t[-1],x.reshape(len(x),-1)]
if __name__=='__main__':
    data={}
    for k,(rig,c) in roles.items():
        a=data[k]=sample(rig,c);q=a[:,1:].reshape(-1,9,3)
        print(k,len(a),'head range',np.ptp(q[:,2],axis=0).round(2),'peak right',q[:,5,2].max().round(2),'hip at end',q[-1,0].round(2))
    np.savez(P/'work/donors.npz',**data)
    for i,keys in enumerate(('LF GW'.replace(' ',''),'ABCDEO','SHIJKZ')):
        im=Image.new('RGB',(8*172,len(keys)*2*188),'#212835'); d=ImageDraw.Draw(im)
        for row,k in enumerate(keys):
            a=data[k]
            for j,u in enumerate(np.linspace(0,1,8)):
                q=a[np.abs(a[:,0]-u).argmin(),1:].reshape(-1,3)
                for side in range(2):
                    def pt(v):return (j*172+83+v[side]*[73,-73][side],(row*2+side)*188+174-v[2]*73)
                    def poly(points,col):d.polygon([pt(np.array(x)) for x in points],col)
                    def line(a,b,col,w):d.line([pt(a),pt(b)],col,w)
                    hip,ch,h,rs,re,rw,ls,le,lw=q
                    out=np.eye(3)[side]
                    poly([hip-.15*out,ch-.21*out,ch+.21*out,hip+.15*out,.39*out,-.39*out],'#a68566')
                    line(ch,h,'#afa689',10)
                    x,y=pt(h+[0,0,.065]);d.ellipse((x-8,y-10,x+8,y+10),'#e7e6cc')
                    for s,e,w in ((ls,le,lw),(rs,re,rw)):
                        line(ch,s,'#cab59a',10);line(s,e,'#bc9775',14);line(e,w,'#957052',12)
                        poly([e,w,w+[0,0,-.34]],'#957052')
                    f=rw-re; blade=np.cross([1,0,0],f)
                    line(rw,rw+.47*blade/max(.001,np.linalg.norm(blade)),'#ff453d',4)
            d.text((5,row*376+6),k+'   '+roles[k][0],'white')
        im.save(P/f'review/stopB/audition{i}.jpg',quality=92)
