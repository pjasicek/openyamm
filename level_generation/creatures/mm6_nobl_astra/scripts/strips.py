"""Contact sheets of the native frames, motion sources, installed model and candidate."""
from film import *
from actions import durations,gaits
from review import frame
from PIL import ImageFont
def reference_pose(name,clip,phase):
    m,N=data(name)
    world=m.world(m.sample(clip,m.clip_times(clip)[-1]*phase))
    v=[];tri=[]
    for p,f in m.skinned_positions(world):
        tri.extend(f+len(v))
        v.extend(p@C.T*1000)
    if name=='old':
        M=world[N.index('Sword')]
        tri.extend(blade['tri']+len(v))
        v.extend((blade['v']@M[:3,:3].T+1000*M[:3,3])@C.T)
    v=np.asarray(v)
    tri=np.asarray(tri)
    a,b,c=v[tri].transpose(1,0,2)
    normals=np.zeros_like(v)
    for j in range(3):np.add.at(normals,tri[:,j],np.cross(b-a,c-a))
    return dict(v=v,tri=tri,n=unit(normals))
def sprite(role,p,view,w,h):
    stem=dict(Attack='at',Death='de',Dead='de',Fidget='fi',Hit='wi',Standing='st').get(role,'wa')
    i={0:0,-90:2,180:4}[view]
    root=P.parent/'mm6_nobl/native'
    files=sorted(root.glob('nobl'+stem+'*'+str(i)+'.png'))
    if not files:return None
    k=len(files)-1 if role=='Dead' else round(p*(len(files)-1))
    pic=Image.open(files[k]).convert('RGBA')
    pic=pic.crop(pic.getbbox())
    f=min((w-10)/pic.width,(h-18)/pic.height)
    pic=pic.resize((round(pic.width*f),round(pic.height*f)),Image.Resampling.NEAREST)
    canvas=Image.new('RGBA',(w,h))
    canvas.paste(pic,((w-pic.width)//2,h-9-pic.height))
    return background(canvas)
def strip(role):
    name,sourceRole={'Attack':('nobleman','AttackMelee'),'Hit':('nobleman','Hit'),
        'Fidget':('highwayman','Fidget2'),'Death':('lichking','Death2'),'Dead':('lichking','Death2'),
        'Jog':('nobleman','Running'),'Sprint':('clansoldier','Running'),'Running':('clansoldier','Running'),
        'Walk2':('nobleman','Walking')}.get(role,('nobleman',role))
    donors=[(name,sourceRole)]
    if role in ('Attack','Walking','Walk2'):donors.append(('highwayman',sourceRole))
    if role=='Death':donors.append(('lizardorc','Death'))
    if role=='Hit':donors.append(('nobleman','Hit2'))
    t,x,r=loadtake(role)
    angles=[0,-90]+([180] if role in gaits or role=='Standing' else [])
    dead=role in ('Death','Dead')
    wide=dead or role=='Attack'
    w,h=(192,152) if wide else (174,154)
    rows=['MM6']+[n+' '+k for n,k in donors]+['Installed','Astra']
    cols=[[] for a in angles]
    steps=np.linspace(0,1,12,endpoint=role not in gaits and role!='Standing')
    if role=='Attack':steps=np.array([0,.15,.25,.30,.40,.45,.53,.60,.67,.73,.80,.95])/t[-1]
    for column,phase in enumerate(steps):
        j=np.argmin(abs(t-phase*t[-1]))
        motion=[reference_pose(n,k,1 if role=='Dead' else phase) for n,k in donors]
        motion+=[reference_pose('old',role,phase),modelpose(x[j],r[j])]
        for group,angle in zip(cols,angles):
            frames=[sprite(role,column/11,angle,w,h)]
            for index,m in enumerate(motion):
                center=(0,-640 if dead else -260 if wide else 0,850)
                span=2390 if wide else 2110
                if index==0 and name=='clansoldier':
                    center,span=(0,0,1030),2390
                if role=='Dead':center,span=(0,-520,320),2050
                frames.append(frame(m,angle,w,h,center,span,elevation=6))
            group.append(frames)
    out=[]
    for angle,group in zip(angles,cols):
        for j,k in enumerate(rows):
            cells=[q[j] for q in group]
            if cells[0] is None:continue
            row=sheet(cells,12)
            text=f"{role}    /    "+{0:'Front',-90:'Profile',180:'Back'}[angle]+f"    /    {k}"
            if j==len(rows)-1:text+='      '+ '    '.join('%.2f'%float(t[np.argmin(abs(t-p*t[-1]))]) for p in steps)+' s'
            out.append(label(row,text))
    sheet(out,1).save(strips/f'{role}.png')
    print(role,flush=True)
if __name__=='__main__':
    for role in sys.argv[1:] or durations:strip(role)
