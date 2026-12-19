"""Front-side key and sky fill, sampled after the runtime ramp lookup."""
from swatches import *
def layers(source=None):
    if source is None:
        config()
        source=maps
    cfg=json.loads((source/'ramps.json').read_text())
    def img(part,kind):
        return np.array(Image.open(source/f'{part}_{kind}.png'))
    return [(img(part,'basecolor'),img(part,'mask'),mat['ramps']) for part,mat in zip(('body','head'),cfg['materials'])]
picked=looks[::4]

def standing():
    m=np.load(work/'motion.npz')
    pose=np.load(work/'Standing_actual.npy',mmap_mode='r')[0]
    normals=np.einsum('tijk,tik->tij',np.einsum('ij,jkl->ikl',m['weights'],m['StandingR'][0])[tri],data['normals'])
    return (pose,tri,unit(normals),mesh[3],mesh[4])

def lineups(pose=None):
    if pose is None:pose=standing()
    for a,name in [(0,'nine_front'),(180,'nine_back')]:
        grid(name,3,[(f'{look}   /   pal{353+j}',render(pose,images,a,[0,0,825],1710,380,756,look))
                    for j,look in enumerate(looks)])
def heads(suffix=''):
    grid('nine_heads'+suffix,6,[(f'{look}   /   pal{353+j}',render(mesh,images,a,[0,-6,1522],284,500,586,look))
                         for j,look in enumerate(looks) for a in (0,-33)])
def comparison(variants=None):
    originals=[(raw(part,'base_color'),None,None) for part in ('body','head')]
    panels=[]
    sources=[('Raw 4K',originals,None)]
    sources.extend((label+'   /   aa',paint,looks[0]) for label,paint in (variants or [('Graded',images)]))
    for angle in [0,-33]:
        for label,layers_,dye in sources:
            frame=render(mesh,layers_,angle,[0,-6,1522],272,1000,1000,dye,unlit=True)
            panels.append((f'{label}   /   {abs(angle)}°   /   unlit',frame))
    grid('raw_vs_graded',len(sources),panels)
def close(pose=None):
    # Keep the camera tied to the original tagged pupils across vertex splits in the export.
    source=standing()
    if pose is None:pose=source
    centre=source[0][tri[tags=='Pupil']].mean((0,1))
    centre[1]+=60
    grid('close_paint',3,[(f'{look}   /   {d/1000:.1f} m   /   {a:+}°',
        render(pose,images,a,centre,.327*d,350,409,look,distance=d))
        for look in picked for d in (1000,1500) for a in (-25,0,25)])
def lods(levels):
    panels=[]
    for l,(mesh,images) in enumerate(levels):
        near=render(mesh,images,0,[0,0,825],1710,410,844,looks[0])
        rear=render(mesh,images,159,[0,0,1438],475,410,437,looks[4])
        h=[580,450,180,72][l]
        small=near.resize((round(410*h/814),round(844*h/814)),Image.Resampling.LANCZOS)
        card=Image.new('RGB',(410,1920),(42,49,58))
        card.paste(near)
        card.paste(rear,(0,850))
        card.paste(small,((410-small.width)//2,1900-small.height))
        panels.append((f'LOD {l}   /   {len(mesh[1]):,} tris   /   {h} px',card))
    grid('lods',4,panels)
def details():
    shots=[('Collar',-10,[0,-70,1370],164,17),('Cuff and hand',43,[331,12,897],386,-7),
           ('Buckle and strap',18,[65,-96,916],273,0),('Hem returns',-13,[0,-77,733],300,-15),
           ('Knee',15,[112,-12,473],302,0),('Shoe',-48,[-161,-22,69],212,12),
           ('Locks',177,[0,90,1448],429,0)]
    grid('details_paint',3,[(look+'   /   '+title,render(mesh,images,a,center,span,416,302,look,tilt=pitch))
                            for title,a,center,span,pitch in shots for look in picked])
bust={6:(0,3.43,640,55),7:(-33.2,3.476,669.9,58.8),8:(90,3.57,611,50),
      9:(180,3.05,626,39),10:(-90,3.57,642,50)}
body=[(-38,6.5,520),(0,-5,505),(181,6,514),(88.5,8,514),(-89.83,4.41,518.2)]
def game(variants=None):
    w,h=80,76
    span=(1650-1424.8)*h/70
    prior=layers(work/'s4c/graded')
    panels=[]
    series=[(2,prior)]+(variants or [(3,images)])
    cols=2*(len(series)+1)
    native=Image.new('RGB',(cols*w,len(looks)*h))
    for j,look in enumerate(looks):
        for i,angle in [(6,0),(7,-33)]:
            _,scale,cx,top=bust[i]
            master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
            ref=Image.new('RGB',master.size,(51,59,68))
            ref.paste(master,mask=master.getchannel('A'))
            px=span*scale/h
            ref=ref.crop((cx-w*.5*px,top-3*px,cx+w*.5*px,top+73*px)).resize((w,h),Image.Resampling.LANCZOS)
            frames=[(f'Master 0{i}',ref)]
            for version,paint in series:
                shot=render(mesh,paint,angle,[0,-6,1537.4],span,w,h,look,ss=4,sun=True)
                frames.append((f'{look}   /   Candidate {version}',shot))
            for label,pic in frames:
                native.paste(pic,((len(panels)%cols)*w,j*h))
                panels.append((f'{label}   /   {abs(angle)}°   /   70 px × 6',
                               pic.resize((6*w,6*h),Image.Resampling.NEAREST)))
    if variants:
        native.save(work/'s4d/heads_native.png')
        grid('heads_game_size',cols,panels)
        return
    # The upper lid should separate the brow and lash even on the foreshortened side.
    frames=(np.asarray(native)@LUMA).reshape(len(looks),h,6,w)
    gaps=[]
    for col,centres in [(2,(31,49)),(5,(46,61))]:
        for x in centres:
            lines=frames[:,:,col,x-2:x+2].mean(2)
            gaps.extend(lines[:,34:36].min(1)-lines[:,[33,36]].max(1))
    assert len(gaps)==36 and min(gaps)>0
    print('Minimum lid separation in luma',round(float(min(gaps)),2))
    native.save(work/'s4c/heads_native.png')
    grid('heads_game_size',6,panels)
def shot(i):
    v=mesh[0]
    master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
    mask=np.array(master)[:,:,3]>127
    w,h=master.size
    if i<5:
        angle,pitch,cx=body[i]
        p=np.deg2rad(pitch)
        y,x=np.nonzero(mask)
        z=v[:,2]*np.cos(p)+np.sin(p)*(v[:,1]*np.cos(np.radians(angle))-v[:,0]*np.sin(np.radians(angle)))
        s=(np.ptp(y)+1)/np.ptp(z)
        center_z=(z.max()+(y.min()-h/2)/s)/np.cos(p)
    else:
        angle,s,cx,top=bust[i]
        center_z=1650-(h/2-top)/s
        pitch=0
    a=np.deg2rad(angle)
    offset=(w/2-cx)/s
    center=[offset*np.cos(a),offset*np.sin(a),center_z]

    original=Image.new('RGB',(w,h),(51,59,68))
    original.paste(master,(0,0),master.getchannel('A'))
    width,height=(330,495) if i<5 else (410,410)
    pair=Image.new('RGB',(width*2,height))
    pair.paste(original.resize((width,height),Image.Resampling.LANCZOS))
    pair.paste(render(mesh,images,angle,center,h/s,width,height,looks[0],tilt=pitch),(width,0))
    return pair
def pairs():
    page=Image.new('RGB',(1496,2640),(32,36,41))
    draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    for i in range(5):
        for j,x in [(i,0),(i+6,670)]:
            art=shot(j)
            y=i*528
            draw.text((x+10,y+6),f'{j:02}   /   Master     +     m352_aa',font=font,fill='white')
            page.paste(art,(x,y+30+(495-art.height)//2))
    page.save(folder/'paint_pairs.png')
if __name__=='__main__':
    mesh=model()
    if sys.argv[1:2]==['4d']:
        # Both exports inherit the same materials, dye ramps and entire body.
        body_paint,head_paint=layers(maps)
        ramps=head_paint[2]
        variants=[]
        for name in ['A','B']:
            root=work/'s4d'/name
            images=[body_paint,(np.array(Image.open(root/'head_basecolor.png')),
                               np.array(Image.open(root/'head_mask.png')),ramps)]
            variants.append((name,images))
            if name in sys.argv[2:]:heads('_'+name)
        if 'game' in sys.argv[2:]:game(variants)
        if 'comparison' in sys.argv[2:]:comparison(variants)
        sys.exit()
    images=layers()
    for task in sys.argv[1:] or ['comparison','lineups','heads','pairs','close','details']:
        dict(game=game,comparison=comparison,lineups=lineups,heads=heads,pairs=pairs,close=close,details=details)[task]()
