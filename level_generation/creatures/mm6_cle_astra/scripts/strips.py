"""Evaluate the saved action strips, using the game's physical eye height and the separate staff."""
import sys
import clay
from clay import np,work,P,folder,Image,ImageDraw,render,unit
from bind import keys,roles,start,size,basis
motion=np.load(work/'motion.npz')
def frames(role):
    v=np.load(work/(role+'_combined.npy'))
    v[:,:-len(clay.pole['v'])]=np.load(work/(role+'_actual.npy'))
    return v/1000
def label(im,t):
    ImageDraw.Draw(im).text((7,5),t,fill='#ece5d9')
    return im
def sheet(images,cols,path):
    w,h=images[0].size
    out=Image.new('RGB',(cols*w,h*((len(images)+cols-1)//cols)))
    for i,im in enumerate(images):out.paste(im,(i%cols*w,i//cols*h))
    out.save(path)
def full(v,a,w=264,h=366,distance=4.,center=None,span=1.94):
    if center is None:
        center=(v.min(0)+v.max(0))/2
    # Fit the whole staff too. Keep height and ground perspective fixed.
    d=np.array([np.sin(np.deg2rad(a))*distance,-np.cos(np.deg2rad(a))*distance,1.6-center[2]])
    u=unit(np.cross([0,0,1],d))
    z=np.cross(unit(d),u)
    loc=v-center
    extent=(abs(loc@np.stack([u*h/w,z]).T)/(1-loc@unit(d)/np.linalg.norm(d))[:,None]).max()
    span=max(span,extent*2.28)
    return render(v,a,w,h,center,span,distance=distance)[0]
def strip(role):
    v=frames(role)
    end=len(v)-1
    cuts=np.linspace(0,end,6).round().astype(int)
    cuts=dict(Death=[0,24,39,57,76,105],Attack=[0,12,20,32,49,68],Cast=[0,12,20,32,49,68],
              Hit=[0,6,12,19,30,45],Dead=[0,0,1,1,2,2]).get(role,cuts)
    pics=[]
    for a,view in [(0,'front'),(90,'side'),(180,'back')]:
        for f in cuts:
            angle=a if role!='Dead' else a+(len(pics)%6-2)*9
            pics.append(label(full(v[f],angle),f'{role}   {view}   {f/60:.2f} s'))
    sheet(pics,6,folder/(role+'.png'))
    pics=[]
    for l,name in enumerate(('Left','Right')):
        ids=np.arange(start+l*size+236,start+(l+1)*size)
        for k,f in enumerate(np.array(cuts)[[0,2,3,4]]):
            p=v[f,ids]
            c=(p.min(0)+p.max(0))*.5
            axis=motion[role+'R'][f,keys.index(name+'Hand')]
            # Keep the second camera off the shaft axis so the finial never hides the fingers.
            look=np.array([[.26,1,.43],[-.44,-.69,.88],[.13,-1,-.28],[-.59,.77,-.32]])[k]
            d=axis@((basis@look)*[1-2*l,1,1])
            
            mask=(clay.tri.min(1)>=start+l*size)&(clay.tri.max(1)<start+(l+1)*size)
            if not l:mask|=clay.tri.min(1)>=len(v[f])-len(clay.pole['v'])
            im=render(v[f],0,286,267,c,.234 if l else .195,direction=unit(d)*3,mask=mask)[0]
            pics.append(label(im,f'{role}   {name}   {f/60:.2f} s'))
    sheet(pics,4,folder/(role+'_hands.png'))
    print(role,flush=True)
def extras():
    v=frames('Standing')[0]
    sheet([label(full(v,a,354,506),f'{a}°') for a in range(0,360,45)],4,folder/'turntable.png')
    for a,name in ((0,'front'),(180,'back')):
        full(v,a,636,954,2.,[.075 if a==0 else .075,-.04,.8],1.87).save(folder/('standing_'+name+'.png'))
    c=[0,-.021,1.406]
    normals=np.load(work/'standing_normals.npy')
    sheet([render(v,a,488,551,c,.524,distance=2,normals=normals)[0] for a in (0,38,90)],3,P/'review/head_game.png')
    for role in ('Death','Dead'):
        v=frames(role)[-1]
        for dist in (3,4,5):
            pics=[]
            for a in range(0,360,40):
                pic=full(v,a,424,300,dist,center=np.array([0,-.76,.14]),span=1.42)
                pics.append(label(pic,f'{role}   {dist} m   {a}°'))
            sheet(pics,3,folder/(role+('_floor.png' if dist==4 else f'_floor_{dist}m.png')))
for role in sys.argv[1:] or [*roles,'extras']:
    if role=='extras':extras()
    else:strip(role)
