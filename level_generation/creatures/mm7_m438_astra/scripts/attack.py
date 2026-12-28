"""Orthogonal path traces and a perspective camera at party height."""
from view import *
from scipy.spatial.transform import Slerp
import mesh,subprocess
label='Attack'
t,m=frames(label)
seq=[pose(label,i) for i in range(len(t))]
def save(im,name):im.save(D/(name+'.jpg'),quality=95,subsampling=0)
tip=np.argmax(b['POSITION'][:,2])+n
lines=[(np.array([v[tip] for v,nor in seq]),gold,'Bone tip'),
       (m['B_L_Hand'][:,:3,3]@C.T,(122,208,235),'Left wrist'),
       (m['B_R_Hand'][:,:3,3]@C.T,(235,133,141),'Right stump')]
def trace():
    center=np.array([.06,-.34,.98]);w=840
    im=Image.new('RGB',(w*2,w+65),bg)
    for k,az in enumerate([0,-90]):
        im.paste(render(seq[18],az,center=center,span=2.28,size=w,aa=2),(w*k,50))
        d=ImageDraw.Draw(im)
        for j,(verts,color,caption) in enumerate(lines):
            draw(im,k*w+22+j*165,13,caption,17,color)
            xyz=verts-center
            loc=[tuple(p) for p in (np.c_[xyz[:,0] if not k else -xyz[:,1],-xyz[:,2]]*w/2.28+[w*k+w/2,50+w/2])]
            for i,(x,y) in enumerate(loc):
                r=3 if i<=18 else 2
                if i:d.line((loc[i-1],loc[i]),color,2 if i<=18 else 1)
                d.ellipse((x-r,y-r,x+r,y+r),fill=color)
                if i==18:d.ellipse((x-9,y-9,x+9,y+9),outline='white',width=2)
                if not j and i in (0,10,13,16,17,18,19,21):draw(im,x+5,y-20,str(i),14,cream)
        draw(im,k*w+564,13,'Contact   18    /    0.600 s',17)
    save(im,'trajectory')
def eye(mesh,w=315,h=427):
    return render(mesh,0,-12,(0,0,.898),span=2.38,size=h,w=w,dist=2.72,aa=2)
def film():
    im=Image.new('RGB',(5*315,3*460),bg)
    for j,i in enumerate([0,5,9,12,14,16,17,18,19,20,22,25,30,39,51]):
        x=j%5*315;y=j//5*460
        im.paste(eye(seq[i]),(x,y+30))
        draw(im,x+18,y+6,f'{i}    {min(i,18)/36+max(0,i-18)/30:.3f} s'+('   IMPACT' if i==18 else ''),16,gold if i==18 else cream)
    save(im,'victim')
    im=Image.new('RGB',(6*360,5*350),bg)
    for k,az in enumerate([0,45,-45,90,-90]):
        for j,i in enumerate([7,13,16,18,21,30]):
            x=j*360;y=k*350
            center=point(label,'B_L_UpperArm',i)
            im.paste(render(seq[i],az,0,center,.65,322,360,aa=2),(x,y+22))
            draw(im,x+15,y+2,f'{az:+}°     frame {i}',14,gold)
    save(im,'shoulders')
    # 36 Hz in preparation, 30 Hz after the strike, at real playback speed on a 60 Hz film.
    # Evaluate the local GLB curves at each movie sample before chaining the joints.
    seconds=np.arange(97)/60
    clock=np.minimum(seconds,.5)*36+np.maximum(0,seconds-.5)*30
    class Playback(G):
        def acc(self,k):
            x=super().acc(k).astype(float)
            assert len(x)==len(t)
            keys=np.arange(len(t))
            if x.shape[1]==4:
                return Slerp(keys,Rotation.from_quat(x))(clock).as_quat()
            return np.stack([np.interp(clock,keys,q) for q in x.T],axis=1)
    mesh.reader=Playback('',E/'mm7_m438.glb')
    frames.cache_clear()
    assert np.max(np.abs(pose(label,30)[0]-seq[18][0]))<1.e-6
    out=[]
    for frame in range(97):
        sec=frame/60
        current=pose(label,frame)
        im=Image.new('RGB',(978,520),bg)
        im.paste(eye(current,446,478),(0,36))
        im.paste(render(current,-90,0,(0,-.37,.966),2.18,478,532,aa=2),(446,36))
        draw(im,20,8,'Party at eye height',18,cream)
        draw(im,453,8,'Right side',18,cream)
        draw(im,690,8,f'{sec:.3f} s'+('   IMPACT' if frame==30 else ''),18,gold)
        out.append(im.tobytes())
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24',
        '-s','978x520','-r','60','-i','-','-an','-vcodec','libx264','-threads','4','-pix_fmt','yuv420p',
        '-crf','15','-movflags','+faststart',str(D/'attack_game_speed.mp4')],input=b''.join(out),check=True,timeout=90)
trace();film()
