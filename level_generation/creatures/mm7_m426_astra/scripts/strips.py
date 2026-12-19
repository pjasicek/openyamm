"""Review clay from the reopened 60 Hz preview samples. Motion rows use the player's eye height."""
from preview import *
from review import draw,sheet,camera,Image,ImageDraw,ImageFont
@lru_cache(3)
def read(name):return dict(np.load(work/(name+'.npz')))
def body(name,j):
    q=read(name)
    v=q['v'][j]
    R=q['r'][j]
    n=normals(v,T)
    face=np.isin(tags,['Face','Lip','Eye','Brow','Ear','Pupil','Iris','Lash'])
    n[face]=N[face]@R[index('Head')].T
    return (np.vstack([v,q['staff'][j]]),np.vstack([T,len(v)+wand['tri']]),
            np.vstack([n,wand['normals']@R[len(bones)+1].T]),np.r_[tone,wand['tone']])
def reference(name,u):
    who,clip=sources[name]
    m=actor(who)
    duration,scale,_=motion(who,clip)
    pose=m.world(m.sample(clip,duration*phase(name,u)))
    vs,ts=[],[]
    for v,t in m.skinned_positions(pose):
        ts.append((t[:,::-1] if who=='lichking' else t)+sum(map(len,vs)))
        vs.append(v@C*scale*([-1,1,1] if who=='lichking' else [1,1,1]))
    v,t=np.vstack(vs),np.vstack(ts)
    return v,t,normals(v,t),np.full(len(t),.37)
def picture(obj,angle,width=300,height=320,d=4000,quality=1,center=0,framing=2270):
    axes=camera(angle)
    eye=np.array([0,center,1500])
    q=(obj[0]-eye)@axes.T
    screen=q[:,:2]*(d/(d-q[:,2,None]))
    scale=min(height/framing,(width-10)/(2*abs(screen[:,0]).max()),(height-10)/np.ptp(screen[:,1]))
    offset=np.clip(-scale*(1500-framing*.39),5-height/2+scale*screen[:,1].max(),height/2-5+scale*screen[:,1].min())
    return draw(*obj,axes,eye,width,height,scale,d,(0,offset),quality)[0]
def row(name,n,view,size=(300,320),donor=False):
    for j in np.round(np.linspace(0,frames[name]*2,n)).astype(int):
        obj=reference(name,j/(frames[name]*2)) if donor else body(name,j)
        center=560 if name in falls else 0
        framing=2870 if name in falls or donor else 2580
        yield picture(obj,view,*size,center=center,framing=framing),f'{sources[name][0] if donor else name}   {j/60:.2f} s'
def board(name,items,n):
    images,txt=zip(*items)
    sheet('s3/'+name,images,n,txt)
    print(name,flush=True)
def donors():
    def pairs():
        for name in main:
            for a,b in zip(row(name,8,0,(160,202),True),row(name,8,0,(160,202))):yield from [a,b]
    board('donors',pairs(),16)
def comparisons(names):
    for name in names:
        pictures=[]
        for angle in [0,90,180]:
            for j in np.round(np.linspace(0,frames[name]*2,11)).astype(int):
                obj=body(name,j)
                center=np.clip(obj[0][:,1].mean(),-20,680) if name in falls else 0
                framing=2860 if name in falls else 2630 if name=='Attack' else 2470
                im=picture(obj,angle,310,324,quality=1,center=center,framing=framing)
                pictures.append((im,f'{name}    {angle}°    {j/60:.3f} s'))
        board(name,pictures,11)
def auditions():
    for title,names in [('walk_audition',['Ebora','Evil','King','Walking']),('death_audition',['Fall','Death'])]:
        board(title,(pair for k in names for a in [0,90] for pair in row(k,8,a,(232,252))),8)
    board('turntable',[(picture(body('Standing',0),a,410,500,quality=2),str(a)+'°') for a in range(0,360,30)],4)
def sprites():
    native=P.parent/'mm7_m426/native'
    pairs=[]
    for name,key in zip(main,['s','w','w','a','a','n','d','x','f']):
        files=sorted(native.glob('m426'+key+'?0.png')) if key!='s' else sorted(native.glob('m426sa?.png'))
        for i in range(7):
            j=round(i/6*(len(files)-1))
            source=files[j]
            im=Image.open(source).convert('RGBA')
            im=im.crop(im.getbbox())
            im.thumbnail((149,194),Image.Resampling.NEAREST)
            field=Image.new('RGB',(154,204),(46,50,59))
            field.paste(im,((154-im.width)//2,198-im.height),im)
            pairs.append((field,source.stem))
            t=round(i/6*2*frames[name])
            angle=-45*j if key=='s' else -90 if name in falls else 0
            if name=='Attack':t=[0,10,16,21,31,40,52][i]
            pairs.append((picture(body(name,t),angle,154,204,quality=2,center=550 if name in falls else 0,
                                  framing=2120 if name=='Attack' else 1930),name))
    board('sprite_rows',pairs,14)
def detail():
    items=[]
    for name,j in [('Standing',0),('Attack',40),('Walking',16)]:
        obj=body(name,j)
        q=read(name)
        for k in ['L_Hand','R_Hand','L_Foot','R_Foot']:
            ids_=np.flatnonzero([bones[t].startswith(k[:2]+('Finger' if 'Hand' in k else 'Toe')) for t in J[:,0]])
            pos=mix(q['p'][j,index(k)],q['v'][j,ids_].mean(0),.68)
            a=62 if k.startswith('L') else -62
            im=draw(*obj,camera(a,12),pos,460,440,1.30,1250)[0]
            items.append((im,f'{name}   {j/60:.2f} s    {k}'))
    board('hands_feet',items,4)
    for name in ('Death','Dead'):
        items=[]
        for d in [3000,4000,5000]:
            for a in range(0,360,40):
                for j in ([24,34,40,48,54,60,74,96] if name=='Death' else [6]):
                    obj=body(name,j)
                    pos=[0,540,1500]
                    im=draw(*obj,camera(a),pos,300,300,300/3310,d,(0,-91),1)[0]
                    items.append((im,f'{d/1000:.0f} m   {a}°   {j/60:.2f} s'))
        board(name+'_floor',items,9 if name=='Dead' else 8)
if __name__=='__main__':
    args=sys.argv[1:] or ['donors']
    if 'supine' in args:
        # The shared head check places its camera on world -Y. Turn the whole stage for a supine subject.
        glb=Glb(preview)
        scene=glb.json['scenes'][0]
        glb.json['nodes'].append(dict(name='Inspection',rotation=Rotation.from_euler('x',90,degrees=True).as_quat().tolist(),
                                      children=scene['nodes']))
        scene['nodes']=[len(glb.json['nodes'])-1]
        glb.write(work/'supine.glb')
    if 'all' in args or 'donors' in args:donors()
    comparisons(frames if 'all' in args else [name for name in args if name in frames])
    if 'all' in args or 'extras' in args:
        auditions()
        sprites()
        detail()
