"""Paired views. Reuse 5a cameras and keep the comparison poses and lights fixed."""
from graft5c import *
labels={v4:'v4',new:'5a',candidate:'5c',floor:'Transplant',pfem:'New Sorpigal peasant'}
paths=[v4,new,candidate,pfem]

def sheet(file,title,subtitle,rows):
    table('Druidess     /     '+title,subtitle,rows,file,proof)
    print(file,flush=True)

def portrait(p,angle,game=False,level=0):
    # A 184 mm field gives the donor's full forehead-to-chin height over 600 pixels.
    center=(0 if p==pfem else -.004,-.053,1.511 if p==pfem else 1.526)
    return render(p,angle,center,.184,(800,800),aa=1,game=game,level=level)

def head_rows(models,angles,game=False,clay=True):
    rows=[]
    for a in angles:
        no,frame={0:(6,(628,509,502)),40:(7,(570,512,502)),90:(8,(425,490,522))}[a]
        if models!=paths:no,frame=6,(628,509,502)
        ref=reference(no,800,frame=frame)
        pics=[portrait(p,a,game) for p in models]
        for k in range(2 if clay else 1):
            title=('Soft front' if game else 'Side light') if k==0 else 'Clay'
            names=[f'{no:02d}    /    {a}°    /    {title}']+[labels[p] for p in models]
            rows.append((tuple(names),join([ref]+[pair[k] for pair in pics],len(names))))
    return rows

if __name__=='__main__' and 'transplant' in sys.argv:
    sheet('transplant','Peasant face in the druidess hood',
          'Original donor paint, normals and expression    ·    94% uniform scale    ·    Standing',
          head_rows([floor,pfem],[0,40,90]))

def comparison(no,images,suffix):
    return ((f'{no:02d}   /   {suffix}',*[labels[p] for p in paths]),join(images,5))

def faces():
    sheet('faces','Expression and likeness',
          'Master    /    5a    /    5c    /    New Sorpigal    ·    184 mm field    ·    side light above, soft front light below',
          [row for game in (False,True) for row in head_rows(paths[1:],[0,40],game,False)])
    sheet('head','Jaw, temples and mouth',
          'Standing    ·    identical 184 mm field    ·    side light and unpainted clay',
          head_rows(paths,[0,40,90]))

def party():
    ref=Image.open(next((P/'references_hd').glob('01*'))).crop((237,-23,787,855))
    bg=Image.new('RGB',ref.size,background)
    bg.paste(ref,mask=ref.getchannel('A'))
    rows=[]
    for game in (False,True):
        pics=[bg.resize((620,990),Image.Resampling.LANCZOS)]
        for p in paths:
            pics.append(render(p,0,(0,0,1.225),1.08,(620,990),user=True,game=game,aa=1)[0])
        rows.append(comparison(1,pics,'Soft front' if game else 'Side light'))
    sheet('user_view','Party view','Standing    ·    eye 1.70 m    ·    distance 2 m    ·    13.4° down    ·    second row approximates game light',rows)
    rows=[]
    for a,no in [(0,1),(40,0),(90,3)]:
        pics=[render(p,a,(0,-.035,1.193),.622,(480,480),aa=1,game=True) for p in paths]
        for j,mode in enumerate(('Colour','Clay')):
            label=('Mirrored   /   ' if no==0 else '')+f'{a}°   /   {mode}'
            rows.append(comparison(no,[reference(no,480,no==0)]+[pair[j] for pair in pics],label))
    sheet('torso','Front waves and scale rows','Standing    ·    soft upper front light    ·    unpainted clay uses the same normals and light',rows)

def levels():
    rows=[]
    for l,d in enumerate([5,10,20],1):
        pics=[]
        for p in (candidate,pfem):
            span=200*2*d*np.tan(np.pi/6)/1440
            pic=render(p,0,(0,0,1.35),span,(200,200),l,game=True,aa=2)[0]
            pics.extend([pic.resize((600,600),Image.Resampling.NEAREST),
                         render(p,40,(0,-.04,1.51),.31,(600,600),l,game=True,aa=1)[0]])
        rows.append(((f'{d} m    /    LOD{l}    /    5c','5c    /    enlarged detail','Peasant','Peasant    /    enlarged detail'),join(pics,4)))
    sheet('levels','Distance and topology','Front    ·    1440 lines, 60° vertical field, orthographic angular scale, pixels enlarged 3×    /    40° detail    ·    same mesh at fixed scale',rows)

def arms():
    x=np.load(cache/'new_skin.npy',mmap_mode='r')
    spans=json.loads((cache/'spans.json').read_text())
    arm=part('Armlet','Arm','Hand','Bracer','Nail')
    model,parts=load(pfem,0)
    bind=np.vstack([blender(a['POSITION'])*1000 for a,*_ in parts])
    donorarm=np.isin(cKDTree(pv).query(bind)[1],verts(pg,pt,['Arm','Hand','Cuff','Sleeve']))
    rows=[]
    for key,frame,angle in [('Standing',0,0),('Standing',0,90),('Standing',0,180),
              ('Walking',37,-34),('Attack',9,40),('Cast',23,20),('Hit',30,-38),
              ('Walking',12,34),('Attack',42,68),('Cast',50,60),('Hit',12,10)]:
        no=2 if angle==180 else 3 if angle==90 else 1 if angle==0 else 0
        row=[reference(no,400,0<angle<90,frame=(512,465,720))]
        for p in paths:
            k,f=key,frame
            a=x[spans[key][0]+frame,arm]/1000
            if p==pfem:
                if key=='Cast':k,f='Standing',0
                else:f*=model.clip_times(k)[-1]/load(new,0)[0].clip_times(k)[-1]
                a=pose(p,0,k,f)[0][donorarm]
            center=(a.max(0)+a.min(0))/2
            span=max(.67,np.ptp(camera(a,angle,center)[0][:,:2],axis=0).max()*1.12)
            if k=='Standing':span,center=.775,(0,0,1.08)
            row.append(render(p,angle,center,span,(400,400),key=k,frame=f,aa=1)[0])
        rows.append(comparison(no,row,f'{key} {frame}   /   {angle}°'))
    sheet('arms','Arm and bracer clearance','Static masters    ·    druidess at 60 Hz    ·    peasant at corresponding clip fraction, Standing for Cast    ·    framing follows arms',rows)

if __name__=='__main__' and 'arms' in sys.argv:
    arms()
elif __name__=='__main__' and 'transplant' not in sys.argv:
    faces()
    party()
    levels()
