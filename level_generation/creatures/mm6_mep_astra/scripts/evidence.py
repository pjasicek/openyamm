"""Stage 2 review sheets from evaluated Blender positions and additive look probes."""
from plates import *
from gate import source as master
from look import aim
def draw_head(mesh,cam,size):
    return bg(picture(size,cam,mesh*.001,sel=(T.max(1)<3342)|(T.max(1)>=sec["arms"])))
def portrait():
    actor,p=readclip('Standing')
    rows=[]
    for i,yaw in [(6,-6.5),(7,-36.5)]:
        size=(490,524)
        cam=camera(*size,(0,-.074,1.533),.387,yaw,0,2)
        ref=bg(master(i)[0]).resize((524,524),Image.Resampling.LANCZOS)
        rows.append((f'{i:02} master crop                                      Standing     /     2 m     /     {yaw}°', [ref,draw_head(actor[0],cam,size)]))
    plate(rows,folder/'face.png')
    cells=[]
    for actor_name in ['pman','mep','pmn2']:
        if actor_name=='mep':
            cells.append(scene(actor[0],p[0],0,(564,906),1.935,(0,0,.92),0))
            continue
        data=np.load(work/(actor_name+'.npz'))
        q,faces=data['v'],data['tri']
        _,ix,remap=np.unique(np.round(q,6),axis=0,return_index=True,return_inverse=True)
        size=(392 if actor_name=='pman' else 546,906)
        cam=camera(*size,([0,0,.92] if actor_name=='pman' else [-.08,0,.92]),1.935)
        cells.append(bg(render(q[ix],remap.ravel()[faces],size,cam)))
    plate([('Pman     /     Mep     /     Pmn2                  Standing   ·   468.2 pixels per metre',cells)],folder/'lineup.png')
def turntable():
    q,p=readclip('Standing')
    frames=[]
    for i in range(60):
        frames.append(scene(q[2*i],p[2*i],i*6,(500,710),1.885,(0,0,.85),4))
    frames[0].save(folder/'Standing.webp',save_all=True,append_images=frames[1:],loop=0,duration=77,quality=95)
def look():
    for role,i in [('Walking',12),('Hit',12)]:
        d=np.load(work/(role+'.npz'))
        q=d['r'][i];x=d['x'][i];center=x[head]*.001
        rows=[]
        for yaw,pitch in [(40,16),(45,20),(60,35)]:
            for a in [-yaw,yaw]:
                cells=[]
                for b in (-pitch,pitch):
                    X,R=aim(x,q,role,i,a,b)
                    v=skin(X,R)
                    for view in (a*.55,180+a*.46):
                        size=(328,354)
                        cam=camera(*size,center,.538,view,6,2)
                        cells.append(draw_head(v,cam,size))
                rows.append((f'{role}   {i/60:.3f} s    /    yaw {a:+d}°      ·      down {pitch}°   front and nape                                         up {pitch}°   front and nape',cells))
        plate(rows,folder/('look_'+role+'.png'))
def death():
    q,p=readclip('Dead')
    rows=[]
    cloud=np.vstack((q[0],p[0]))*.001
    at=(cloud.min(0)+cloud.max(0))/2
    for pitch,dist in [(14,5),(38,4),(70,3)]:
        cells=[]
        for yaw in (0,-85,148):
            size=(500,407)
            cam=camera(*size,at,1,yaw,pitch,dist)
            proj=cam[0](cloud)[:,:2]
            span=np.max(np.abs(proj-np.array(size)*.5)*2/np.array(size))*1.065
            cells.append(scene(q[0],p[0],yaw,size,span,at,pitch,dist))
        rows.append((f'Dead    /    {dist} m    ·    elevation {pitch}°    ·    front, right, rear three-quarter',cells))
    plate(rows,folder/'corpse.png')
    q,p=readclip('Death')
    cells=[]
    for i in [17,24,32,40,47,54,60]:
        cells.append(scene(q[i],p[i],-42,(236,268),2.72,(-.25,.25,.95),22))
    plate([('Death   /   release through landing     ·     0.28   0.40   0.53   0.67   0.78   0.90   1.00 s',cells)],folder/'drop.png')
def joints():
    rows=[]
    for role,frame in [('Standing',0),('Attack',51),('Cast',63),('Sprint',9),('Death',65)]:
        v,w=readclip(role)
        q=v[frame];p=w[frame]
        d=np.load(work/(role+'.npz'))
        x=d['x'][frame];S=d['r'][frame,spine]
        yaw=np.degrees(np.arctan2(S[1,0],S[0,0]))
        cells=[]
        for a,s in [(yaw+180,0),(yaw+180,1),(yaw-42,1),(yaw+42,0)]:
            center=(x[rings[s][4]]+x[rings[s][0]])*.0005
            cells.append(scene(q,p,a,(381,300),.539,center,-15 if abs(a-yaw)<100 else 0))
        rows.append((f'{role}     {frame/60:.3f} s      /      rear elbows  L, R     ·     underarm  R, L',cells))
    plate(rows,folder/'sleeves.png')
    rows=[]
    for role,i in [('Standing',0),('Sprint',0),('Attack',66),('Death',48)]:
        v,p=readclip(role)
        x=np.load(work/(role+'.npz'))['x'][i]
        cells=[]
        for a,b in [(0,-36),(51,-18),(164,-42)]:
            cells.append(scene(v[i],p[i],a,(399,373),.641,x[hem]*.001,b))
        rows.append((f'{role}    {i/60:.3f} s     /     lower coat and tassels',cells))
    plate(rows,folder/'hem.png')
def grip():
    rows=[]
    for role,i in [('Standing',0),('Attack',44),('Attack',63),('Cast',63),('Death',29)]:
        v,p=readclip(role)
        d=np.load(work/(role+'.npz'))
        x=d['x'][i,pole];q=d['r'][i,pole]@shaft0
        cloud=np.vstack((v[i],p[i]))*.001
        cells=[]
        for z in [[0,-1,.05],[.88,-1,.42],[-.83,-1,.8],[0,1,.16]]:
            size=(324,274)
            cam=camera(*size,x*.001,.223,direction=q@z,up=q[:,2])
            sel=tri.min(1)>=sec["hand"]+half-48
            cells.append(bg(render(cloud,tri[sel],size,cam,tones[sel])))
        rows.append((f'{role}    {i/60:.3f} s    /    right fist in staff space    ·    front, obliques, back',cells))
    plate(rows,folder/'grip.png')
def comparison():
    v,p=readclip('Attack')
    cells=[]
    for name in 'cde':
        pic=Image.open(P.parent/f'mm6_mep/native/mepatt{name}0.png').convert('RGBA')
        cell=Image.new('RGB',(456,285),'#313944')
        cell.paste(pic,((456-pic.width)//2,285-pic.height),pic)
        cells.append(cell)
    rows=[('Native     /     mepattc0, mepattd0, mepatte0',cells)]
    for yaw in [0,-90]:
        cells=[scene(v[i],p[i],yaw,(456,379),2.193,(-.113,-.18,.99),4) for i in [51,63,68]]
        rows.append((f'Attack      /     {yaw}°    ·    0.850    1.050    1.133 s',cells))
    cells=[scene(v[i],p[i],0,(456,379),2.193,(-.113,-.18,.99),4) for i in [64,65,66]]
    rows.append(('Attack    /    across the front    ·    1.067    1.083    1.100 s',cells))
    v,p=readclip('Cast')
    cells=[]
    for a in (0,-48,-90):
        size=(456,372)
        cam=camera(*size,(-.18,-.34,.9),2.04,a,5)
        cell=scene(v[63],p[63],a,size,2.04,(-.18,-.34,.9),5)
        u,y,_=cam[0](np.load(work/'Cast.npz')['x'][63,socket]*.001)
        ImageDraw.Draw(cell).ellipse([u-7,y-7,u+7,y+7],outline='#7df4dd',width=2)
        cells.append(cell)
    rows.append(('Cast     /     1.050 s     ·     Socket_Staff_Head',cells))
    plate(rows,folder/'impact.png')
if __name__=='__main__':
    for fn in (portrait,look,death,comparison,joints,grip,turntable):
        if len(sys.argv)==1 or fn.__name__ in sys.argv:
            fn()
            print(fn.__name__,flush=True)
