"""Final GLB colour switches using only verified vertices on the reimported pose paths."""
from plates import *

def compare(levels):
    def posed(l,role='Standing',i=0):
        (f,n,uv,j),images=levels[l]
        r=np.einsum('ij,jkl->ikl',motion['weights'],motion[role+'R'][i])
        v=np.load(work/(role+'_reimport.npy'),mmap_mode='r')[i]
        normal=unit(np.einsum('tijk,tik->tij',r[f],n))
        return (v,f,normal,uv,j),images
    def shot(l,a,w,h,c,span,role='Standing',i=0,key=2,**opts):
        return render(*posed(l,role,i),a,c,span,w,h,looks[key],**opts)
    grid('S4_turn',4,[(f'{a}°   /   342',shot(0,a,365,762,[0,0,877],1820)) for a in range(0,360,45)])
    faces=[]
    switches=[]
    for l,size in enumerate([450,180,72],1):
        for j in [0,l]:
            group=[]
            for role,i,a in [('Standing',0,0),('Walking',18,-32),('Jog',20,74),('Fidget',110,160)]:
                m,images=posed(j,role,i)
                v=m[0]
                zmax=v[:,2].max()
                span=np.ptp(v[:,2])
                c=(v.min(0)+v.max(0))/2
                h=size+10
                width=round((np.ptp(v[:,0])*abs(np.cos(np.radians(a)))+np.ptp(v[:,1])*abs(np.sin(np.radians(a))))*size/span)+14
                group.append(render(m,images,a,c,span*h/size,width,h,looks[2],ss=3 if l==1 else 5,sun=True))
            frame=row(*group)
            card=Image.new('RGB',(1070,h),dark)
            assert frame.width<=card.width,frame.width
            card.paste(frame,((card.width-frame.width)//2,0))
            switches.append((f'{size} px    /    LOD {j}     /     Standing     Walking     Jog     Fidget',card))
            views=[]
            for a in (0,-40,138):
                view=shot(j,a,176,168,[0,-6,1626],278,ss=3)
                actual=shot(j,a,66,74,[0,-6,1626],234*74/(.134*size),ss=5,sun=True)
                views.append(row(view,actual))
            faces.append((f'LOD {j}    /    enlarged comparison and face at {size} px actor height',row(*views)))
    grid('S4_faces',2,faces)
    cols=[]
    for label,frame in switches:
        title=Image.new('RGB',(frame.width,30),dark)
        ImageDraw.Draw(title).text((12,4),label,font=font,fill='white')
        q=Image.new('RGB',(frame.width,frame.height+30),dark)
        q.paste(title)
        q.paste(frame,(0,30))
        cols.append(q)
    rows=[row(*cols[j:j+2]) for j in range(0,6,2)]
    out=Image.new('RGB',(rows[0].width,sum(p.height for p in rows)),dark)
    y=0
    for p in rows:
        out.paste(p,(0,y))
        y+=p.height
    out.save(folder/'S4_switch.png')
    group=[]
    for role,i,a,c,span,t in [('Hit',8,0,[-10,293,1296],707,-9),('Death',47,149,[157,1582,163],480,19),
                             ('Dead',0,0,[100,840,120],2000,89.9)]:
        for l in range(4):
            q=shot(l,a,431,382,c,span,role,i,key=5,tilt=t)
            group.append((f'{role}   /   {i/60:.3f} s   /   LOD {l}',q))
    grid('S4_poses',4,group)
    panels=[]
    for label,file in [('MM6 man','mm6_pman_v2'),('MM7 elf',None),('MM6 woman','mm6_pfem'),('MM7 m352','mm7_m352')]:
        m,layers,k=villager(file) if file else (*posed(0),looks[2])
        panels.append((label,render(m,layers,-14,[0,0,905],1880,405,884,k)))
    grid('S4_lineup',4,panels)
