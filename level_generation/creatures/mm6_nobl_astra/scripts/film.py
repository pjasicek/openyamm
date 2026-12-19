from inspect_motion import *
from between import half
from PIL import ImageDraw
import subprocess,json
video=R/'videos'
strips=R/'strips'
video.mkdir(exist_ok=True)
strips.mkdir(exist_ok=True)
def loadtake(role):
    a=np.load(W/f'{role}.npz')
    t,x,r=half(a['t'],a['x'],a['r'])
    if role in ('Running','Sprint'):
        return a['t'],a['x'],a['r']
    if role=='Attack':
        valid=np.abs(t*60-np.round(t*60))<.001
        valid[-1]=True
        t,x,r=t[valid],x[valid],r[valid]
    return t,x,r
def eye(m,view=0,d=5000,w=536,h=408,span=2470,cy=-200):
    a=np.rad2deg(np.arctan2(1500-850,d))
    return background(photo(m,view,w,h,(0,cy,850),span,np.hypot(650,d),elevation=a)[0])
def movie(name,frames,fps):
    from tempfile import TemporaryFile
    with TemporaryFile(dir=W) as f:
        for im in frames:f.write(im.tobytes())
        f.seek(0)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','3','-f','rawvideo','-pix_fmt','rgb24',
                        '-s',f'{im.width}x{im.height}','-r',str(fps),'-i','pipe:0','-c:v','libx264','-threads','3',
                        '-preset','fast','-crf','16','-pix_fmt','yuv420p',str(video/(name+'.mp4'))],
                       stdin=f,check=True,timeout=100)
def frames(role):
    t,x,r=loadtake(role)
    body=[]
    for i,time in enumerate(t):
        if i==len(t)-1:break
        m=modelpose(x[i],r[i])
        cy=-750 if role in ('Death','Dead') else -200
        front=eye(m,cy=cy)
        side=eye(m,-90,cy=cy)
        if role=='Attack' and i in (18,27,32,36,40,48):
            body.append(label(front,f"Player    /    {time:.3f} s"))
            body.append(label(side,f"Profile    /    {time:.3f} s"))
        img=sheet([front,side],2)
        yield label(img,f'{role}     {time:.3f} s      /      5 m      /      eye height 1.50 m')
    if body:sheet(body,4).save(R/'impact.png')
def strength():
    t,x,r=loadtake('Attack')
    out=[]
    def measure(name,t,h,tip,sh,hips):
        speed=lambda x:round(float(np.max(length(np.diff(x,axis=0))/np.diff(t))*.001),2)
        yaw=np.rad2deg(np.unwrap(np.arctan2(sh[:,1],sh[:,0])))
        record=[name,speed(h),speed(tip) if tip is not None else '-',round(float(np.ptp(yaw)),1),round(float(hips[0,2]-hips[:,2].min()),1)]
        out.append(record)
    for name in ['highwayman','nobleman','old']:
        role='Attack' if name=='old' else 'AttackMelee'
        tt=np.linspace(0,source(name).clip_times(role)[-1],73)
        xx,rr=poses(name,role,tt)
        N=data(name)[1]
        def joint(k):
            return xx[:,N.index(('B_'+k.replace(' ','_')) if name=='old' else k)]
        tip=None
        if name=='highwayman':
            k=N.index('Ybasesword')
            tip=xx[:,k]+785*rr[:,k,:,0]
        if name=='old':
            k=N.index('Sword')
            tip=xx[:,k]+785*rr[:,k,:,1]
        measure(name,tt,joint('R Hand'),tip,joint('L UpperArm')-joint('R UpperArm'),joint('Pelvis'))
    S=r[:,ids['Sword']]@socket
    tip=x[:,ids['Sword']]+785*S[:,:,1]
    measure('Astra',t,x[:,ids['R Hand']],tip,x[:,ids['L UpperArm']]-x[:,ids['R UpperArm']],x[:,0])
    path(x,r,t)
    (R/'attack_first.json').write_text(json.dumps(dict(columns=['source','hand_mps','tip_mps','shoulders_deg','drop_mm'],values=out,
         tip_mm=tip.round(2).tolist(),time=t.tolist()),indent=2))
    print(out)
if __name__=='__main__':
    for role in sys.argv[1:]:
        if role=='Attack':strength()
        movie(role,frames(role),(len(loadtake(role)[0])-1)/loadtake(role)[0][-1])
