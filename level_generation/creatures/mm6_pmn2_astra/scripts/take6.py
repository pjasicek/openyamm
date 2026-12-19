"""Source axes, clip roster and retarget study on the frozen skin."""
from motion import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from PIL import ImageDraw, ImageFont
w=P/'work/s6a'
out=P/'review/s6a'
walks=['StaffWalkWithStaff','StaffWalkSlowWithStaff','StaffWalk','Walk','Standard Walk','Standing Walk Forward (2)']
runs=['StaffRunForward','Standard Run','Running (4)','Running (3)','Medium Run']
blows=['StaffAttack'+str(i) for i in range(1,7)]
casts=sorted(p.stem for p in w.glob('StaffCast*.npz'))
hits=['StaffGetHitF1','StaffGetHitF2']
falls=["StaffDeath1","StaffKnockdown1","Standing React Death Backward","Standing Death Backward 01","Falling Back Death","Two Handed Sword Death","Sword And Shield Death","Standing Death Right 02"]
alltakes=walks+runs+blows+casts+hits+falls
def length(v):return np.linalg.norm(v,axis=-1)
def align(a,b):return spin(*arc(unit(a),unit(b)))
def angles(r):
    return Rotation.from_matrix(r).as_euler('xyz',degrees=True)
def source(name):
    d=np.load(w/(name+'.npz'))
    M=d['M'];B=d['B']
    x=M[:,:,:3,3]*957/B[0,2,3]
    r=M[:,:,:3,:3]@trans(B[:,:3,:3])
    return x,r
def heading(d):
    return np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,0])))
def shift(x,ref):
    return x-ref
def rough(name):
    p,Q=source(name)
    gait=name in walks+runs
    mid=p[:,0].mean(0) if gait else p[0,0]
    armturn=heading(p[:,7]-p[:,15])
    print(name,len(p)-1,round(np.ptp(armturn)),round(np.ptp(p[:,9,1])),round(np.ptp(p[:,17,1])))
    result=[]
    for i in np.rint(np.linspace(0,len(p)-1,8,endpoint=not gait)).astype(int):
        v,r=p[i],Q[i]
        x=heads.copy();q=np.tile(I,(len(x),1,1))
        x[hips]+=v[0]-mid
        q[hips]=r[0]
        x[spine]=x[hips]+q[hips]@(heads[spine]-heads[hips])
        q[spine]=r[3]
        for j in range(3,len(x)):
            k=parent[j]
            x[j]=x[k]+q[k]@(heads[j]-heads[k])
            q[j]=q[k]
        q[neck]=blend(q[spine],r[4],.5)
        x[head]=x[neck]+q[neck]@(heads[head]-heads[neck])
        q[head]=q[hair]=r[5]
        x[hair]=x[head]+q[head]@(heads[hair]-heads[head])
        for s,(u,h,t,k,a) in enumerate(legs):
            j=7+8*s
            sign=1-2*s
            x[a]=v[j+5]-[mid[0],mid[1],p[:,j+5,2].min()-134]
            x[k]=.5*(x[a]+x[hips])+(v[j+4]-(v[j+3]+v[j+5])/2)+[sign*60,0,-75]
            x[t]=.51*(x[h]+x[k])+[0,0,90]
            x[h,1]+=.22*(x[k,1]-x[h,1])
            q[a]=r[j+5]
            q[k]=blend(I,r[j+4],.46)
            q[t]=blend(I,r[j+3],.53)
            ids=limbs[s]
            U=x[spine]+q[spine]@np.array([sign*260,0,293])+v[j]-v[j-1]-r[3]@[sign*195,0,0]
            de=unit(v[j+1]-v[j])
            dw=unit(v[j+2]-v[j+1])
            x[ids[0]]=U+de*101
            x[ids[4]]=U+de*245
            if s and gait:
                dw=unit(dw+[-.6,-1.2,.88])
            x[ids[-1]]=x[ids[4]]+dw*245
            q[ids[0]]=align(A[s*15+4]-A[s*15],de)
            F=unit(np.array([-.387,-1.,0.])) if s else unit(A[30]-A[4])
            q[ids[-1]]=align(F,dw)
            q[ids[12:15]]=q[ids[-1]]
            x[ids[12:15]]=x[ids[-1]]+(heads[ids[12:15]]-heads[ids[-1]])@q[ids[-1]].T
            for z in [sockets[s]]+sum(chain[s*5:s*5+5],[]):
                pa=parent[z];x[z]=x[pa]+q[pa]@(heads[z]-heads[pa]);q[z]=q[pa]
            points,rots=x[ids],q[ids]
            flex(points,rots,f[s],sign,None,pi*s)
            x[ids],q[ids]=points,rots
        attach(x,q)
        actor=skin(x,q)
        result.append(np.vstack([actor,stick(x,q)])-[0,0,actor[:,2].min()])
    return result
def font(n,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def audition():
    import clay
    for name in alltakes:
        if (w/(name+'.png')).exists():continue
        frames=rough(name)
        strip=Image.new('RGB',(16*124,166))
        for j,pose in enumerate(frames):
            for k,angle in enumerate([0,-90]):
                tile=clay.render(pose/1000,angle,124,166,[*(pose[3316:3500,:2].mean(0)/1000),.88],3.05,distance=5)[0]
                strip.paste(tile,(124*(2*j+k),0))
        strip.save(w/(name+'.png'))
def sheet(notes=None):
    pic=Image.new('RGB',(2384,len(alltakes)*170+60),'#17212b')
    draw=ImageDraw.Draw(pic)
    draw.text((14,15),'FREE HAVEN   /   MOTION TESTS      •      Rough transfers before foot locks, cloth and grip correction      /      front + right side at each phase',font=font(22,True))
    for j,k in enumerate(alltakes):
        y=60+170*j
        pick=notes and notes[j].startswith('✓')
        draw.rectangle((0,y,397,y+165),fill='#19635e' if pick else '#242f3b')
        draw.text((12,y+15),k,font=font(17,True))
        if notes:draw.multiline_text((12,y+55),notes[j],font=font(17),spacing=6,fill='#dce6ee')
        pic.paste(Image.open(w/(k+'.png')),(400,y))
    if notes:pic.save(out/'auditions.png')
    else:
        for i in range(0,len(alltakes),7):
            pic.crop((0,60+i*170,2384,60+(i+7)*170)).resize((1728,863)).save(w/f'tries{i}.png')
if __name__=='__main__':
    audition()
    sheet()
