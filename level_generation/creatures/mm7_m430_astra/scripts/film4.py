"""Evaluate the complete Wight GLB, following the wrists and the new hair controls in close shots."""
from boards import *
assert final
def wrists(c):
    t,p,q,w=motion(c)
    poses=[p(i) for i in range(len(t))]
    for label,sign in [('R',-1),('L',1)]:
        key='B_'+label+'_Hand'
        anchors=q[key];rows=[]
        for start in range(0,len(t),8):
            for side in [sign,-sign]:
                row=[]
                for i in range(start,min(start+8,len(t))):
                    eye=C@w[key][i,:3,:3]@np.array([side*.87,.35,.55])
                    a=np.degrees(np.arctan2(eye[0],-eye[1]))
                    el=np.degrees(np.arctan2(eye[2],np.linalg.norm(eye[:2])))
                    row.append(cap(pic(poses[i],a,el,anchors[i],.45,226,ss=1),f'{label}   {c}  {i}',c=='Attack' and i==18))
                rows.append(row)
        tile(rows,'wrist_'+label+'_'+c)
def nape(c):
    t,p,q,w=motion(c)
    poses=[p(i) for i in range(len(t))]
    rows=[]
    for start in range(0,len(t),10):
        for az,el in [(90,0),(130,-19),(180,8)]:
            row=[]
            for i in range(start,min(start+10,len(t))):
                x=poses[i]
                at=x[verts=='Hair'].mean(0)
                row.append(cap(pic(x,az,el,at,.55,168,ss=1),f'{c} {i}   {az}°',c=='Attack' and i==18,h=19))
            rows.append(row)
    tile(rows,'hair_'+c)
def paths():
    t,p,q,w=motion('Attack')
    tip=q['Dagger']-(w['Dagger'][:,:3,1]@C.T)*.535
    rows=[]
    for az in (0,-90):
        r,u,d=fast.view_axes(az,0)
        at=np.array([0,-.4,1.09])
        im=pic(p(18),az,0,at,2.50,930)
        pen=ImageDraw.Draw(im)
        for trail,c in [(tip,'#ff815e'),(q['B_R_Hand'],'#ffdd8c'),(q['B_Pelvis'],'#c5f3d9'),(q['B_L_Hand'],'#aacaff')]:
            path=465+(trail-at)@np.stack([r,-u],1)*930/2.5
            pen.line(list(map(tuple,path)),c,width=1)
            for i,(x,y) in enumerate(path):
                s=7 if i==18 else 3
                pen.ellipse((x-s,y-s,x+s,y+s),outline=c,width=2)
        rows.append(cap(im,'Tip   /   R wrist   /   hips   /   L wrist'))
    tile([rows],'paths')
    gt=np.arange(43)/30
    _,p,q,w=motion('Attack',sample=np.minimum(gt,.5)*1.2+np.maximum(0,gt-.5))
    movie=[]
    for i,sec in enumerate(gt):
        x=p(i);im=Image.new('RGB',(1344,480),bg)
        for j,(a,at,size,persp) in enumerate([(0,(0,0,1.46),2.52,2.06),(0,(0,-.42,1.05),2.45,None),(-90,(0,-.42,1.05),2.45,None)]):
            im.paste(cap(pic(x,a,0,at,size,448,persp=persp,ss=1),f'{sec:.3f} s'+('   CONTACT' if i==15 else ''),i==15),(448*j,0))
        movie.append(im.tobytes())
    cmd=['ffmpeg','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1344x480','-r','30','-i','-','-an','-vcodec','libx264','-threads','2','-pix_fmt','yuv420p','-crf','16',str(B/'attack.mp4')]
    subprocess.run(cmd,input=b''.join(movie),check=True,timeout=60)
for job in sys.argv[1:]:
    if job=='paths':paths()
    elif job.startswith('hand'):wrists(job[4:])
    else:nape(job)
