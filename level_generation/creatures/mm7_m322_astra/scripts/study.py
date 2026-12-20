"""FHP native poses with a hanging staff at the left hand. No change to donor animation."""
from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]
C=P.parent
R=C.parents[1]
sys.path.insert(0,str(C/'claude_shared/floor'))
from glb_pose import Glb, Model

def mesh(model,world):
    vs,ts=[],[]
    for v,t in model.skinned_positions(world):
        ts.append(t+sum(map(len,vs)))
        vs.append(v[:,[0,2,1]]*[1,-1,1])
    return np.vstack(vs),np.vstack(ts)

def staff():
    m=Model(Glb(R/'assets_source/worlds/mm7/models/mm7_m322_staff.glb'))
    return mesh(m,m.world({}))

if __name__=='__main__':
    pole,pt=staff()
    print('staff',pole.min(0),pole.max(0),len(pt))
    for z in np.unique(pole[:,2].round(4)):
        if abs(z)<.1:
            xy=pole[pole[:,2].round(4)==z,:2]*1000
            print(z,len(xy),xy.mean(0),np.ptp(xy,axis=0))
    m=Model(Glb(C/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb'))
    w=m.world(m.sample('stand1',0))
    v,t=mesh(m,w)
    print('donor',v.min(0),v.max(0),len(t),w[[64,66],:3,3])
    for f in sorted((P/'references_hd').glob('*.png')):
        im=Image.open(f)
        print(f.name,im.getchannel('A').point(lambda x:255*(x>127)).getbbox())
    native=C/'mm7_m322/native'
    other=C/'mm7_m322_claude/references_native'
    frames=sorted(native.glob('*.png'))
    print('native same files',sum(a.read_bytes()==(other/a.name).read_bytes() for a in frames),len(frames))
    assert len(frames)==84 and all(a.read_bytes()==(other/a.name).read_bytes() for a in frames)
    # Native centre of palm halfway from wrist to end effector. Keep the hanging pole vertical
    # to expose the required lift, instead of hiding floor error with arbitrary wrist rotations.
    sheet=Image.new('RGB',(6*260,7*235),'#242c36')
    pen=ImageDraw.Draw(sheet)
    rom={}
    ground=v[:,2].min()
    for r,clip in enumerate(('stand1','Walk','run','Fidget4','Wince2','Die1','Dead')):
        c='Die1' if clip=='Dead' else clip
        dur=m.clip_times(c)[-1]
        times=np.linspace(0,dur,6) if clip!='Dead' else [dur]*6
        line=[]
        for time in (m.clip_times(c) if clip!='Dead' else [dur]):
            a=m.world(m.sample(c,time))[:,[0,2,1],3]*[1,-1,1]
            u,b=np.diff(a[[62,63,64]],axis=0)
            line.append([np.rad2deg(np.arccos(np.clip(u@b/np.linalg.norm(u)/np.linalg.norm(b),-1,1))),
                         a[42,2]-ground,a[[64,66],2].mean()-ground+pole[:,2].min()])
        rom[clip]=dict(seconds=dur if clip!='Dead' else 0,
                       elbow_head_butt=np.round([np.min(line,0),np.max(line,0)],4).tolist())
        for col,time in enumerate(times):
            world=m.world(m.sample(c,time))
            v,t=mesh(m,world)
            grip=world[[64,66],:3,3].mean(0)[[0,2,1]]*[1,-1,1]
            pts=np.vstack((v,pole+grip))
            tri=np.vstack((t,pt+len(v)))
            az=np.radians([0,47,90,0,47,90][col])
            U=np.array([np.cos(az),np.sin(az),0])
            D=np.array([np.sin(az),-np.cos(az),0])
            x,y=col*260,r*235
            X,Y=pts@U,pts[:,2]-ground
            s=min(94,235/np.ptp(X),206/(max(0,Y.max())-min(0,Y.min())))
            f=y+222+s*min(0,Y.min())
            coords=np.stack((x+130+(X-.5*(X.max()+X.min()))*s,f-Y*s),1)
            pen.line((x,f,x+260,f),'#727f8a')
            a,b,d=pts[tri].transpose(1,0,2)
            n=np.cross(b-a,d-a)
            L=np.clip(n@(.8*D-.4*U+[0,0,.5])/np.maximum(np.linalg.norm(n,axis=1),1e-8),0,1)
            for i in np.argsort((a+b+d)@D):
                rgb=np.array([227,157,83] if i>=len(t) else [155,199,221])*(.48+.52*L[i])
                pen.polygon(list(map(tuple,coords[tri[i]])),tuple(map(int,rgb)))
            pen.text((x+6,y+3),f'{clip}   {time:.2f} s   {np.degrees(az):.0f}°','#f7e6cc')
    sheet.save(P/'review/donor_staff.png')
    (P/'review/donor.json').write_text(json.dumps(rom,indent=2))
    im=Image.open(native/'m322sa0.png')
    print(im.mode,im.getbbox())
