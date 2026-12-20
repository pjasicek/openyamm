"""Stage 1 comparison plates and checks against the evaluated Blender mesh."""
from measure import *
from poses import grid,poses
import revision
from compare import plates
import fairing
from PIL import ImageOps
normals=surface['normals']
sections=json.loads((work/'sections.json').read_text())
background=(45,50,57)

def features(i,ref,project,stop):
    image=ImageOps.grayscale(ref).convert('RGB')
    pen=ImageDraw.Draw(image)
    pen.line((0,stop,image.width,stop),(201,181,137),2)
    xy=project(v)
    a,b,c=xy[tri].transpose(1,0,2)
    facing=np.linalg.det(np.stack([b-a,c-a],axis=-1))<0
    edge={}
    seams=set(map(tuple,surface['sharp']))
    for j,t in enumerate(tri):
        for m,n in zip(t,np.roll(t,1)):
            k=tuple(sorted((m,n)))
            if k not in edge:
                edge[k]=j
                continue
            l=edge[k]
            if not (facing[j] or facing[l]):continue
            if (i==8 and v[m,0]<0) or (i==10 and v[m,0]>0):continue
            if i==7 and v[m,0]>0 and (tags[j] in ['Ear','Hoop'] or tags[l] in ['Ear','Hoop']):continue
            pair={tags[j],tags[l]}
            border=len(pair)==2 and pair&{'Eye','Lash','Brow','Ear','Lip','Hair'} and not pair&{'Iris','Limbus','Pupil'}
            contour=facing[j]!=facing[l] and pair&{'Ear','Hoop'}
            if border or contour or pair=={'Lip'} and k in seams:
                pen.line([tuple(xy[m]),tuple(xy[n])],(27,235,230),2)
    for check in stats['picks'][i].values():
        x,y=check['reference']
        pen.line((x-5,y,x+5,y),(255,176,25),3)
        pen.line((x,y-5,x,y+5),(255,176,25),3)
        x,y=check['projection']
        pen.ellipse((x-5,y-5,x+5,y+5),outline=(255,67,118),width=2)
    image.crop((0,0,image.width,stop+12)).resize((1000,round((stop+12)*1000/image.width))).save(folder/f'features_{i:02}.png')

def masters():
    pairs=[]
    for i in [0,1,2,3,4,6,7,8,9,10]:
        master,mask,project,params,r,end=view(i)
        pic,project3,alpha=photo(v,*params,normals=normals,roll=r)
        assert np.allclose(project3(v)[:,:2],project(v))
        numbers(i,alpha,mask,end,project)
        ref=Image.new("RGB",pic.size,background)
        ref.paste(master,mask=master.getchannel('A'))
        for label,image in [('clay',pic),('overlay',Image.blend(ref,pic,.5))]:
            image.thumbnail((720,960),Image.Resampling.LANCZOS)
            image.save(folder/f'{label}_{i:02}.png')
        if i>=6:
            pairs.append((pic.resize((422,422)),f'{i:02}    /    M342'))
            pairs.append((ImageOps.grayscale(ref).convert('RGB').resize((422,422)),f'{i:02}    /    Master'))
        if i in points:features(i,ref,project,end)
    grid(pairs,2,folder/'head_pairs.png')

def details():
    h=unit(np.array([.425,-.15,-.893]))
    back=unit(np.cross(h,[.56,.82,.22]))
    hands=[]
    for side,name in [(1,'Left'),(-1,'Right')]:
        mirror=np.array([side,1,1])
        center=([351,1,940]+h*83)*mirror
        mask=np.isin(tags,['Arm','Hand','Nail'])&(side*v[tri,0].mean(1)>0)
        for label,f in [('back',back),('palm',-back),('edge',np.cross(back,h))]:
            x,y,z=f*mirror
            img=photo(v,np.degrees(np.arctan2(x,-y)),320,420,center,236,np.degrees(np.arcsin(z)),
                      normals=normals,up=-h*mirror,mask=mask)[0]
            hands.append((img,name+'   /   '+label))
    grid(hands,3,folder/'hands.png')
    clothing=[]
    for name,a,c,span,pitch,omit in [
        ('Front',0,(0,-80,1185),406,2,[]),
        ('Back   /   hair hidden',180,(0,65,1185),406,2,['Hair']),
        ('Gathered sleeve',23,(242,2,1176),468,4,[]),
        ('Belt and scabbard',34,(94,-42,957),526,3,['Arm','Hand','Nail','Cuff','Sleeve','Frill']),
        ('Shoes   /   skirt hidden',54,(126,-49,106),279,8,['Petticoat','Lining','Ruffle','Skirt','Return']),
        ('Slit and turned edge',-18,(0,-193,263),468,-7,[])]:
        pic=photo(v,a,422,451,c,span,pitch,normals=normals,mask=~np.isin(tags,omit))[0]
        clothing.append((pic,name))
    grid(clothing,3,folder/'dress.png')
    hair=[]
    for a,p in [(0,35),(90,35),(180,35),(180,0)]:
        pic=photo(v,a,422,478,(0,33,1450),618,p,normals=normals)[0]
        hair.append((pic,f'{a}°   /   elevation {p}°'))
    grid(hair,2,folder/'hair.png')

def comparison():
    standing=[]
    for i,a in [(0,0),(2,-90)]:
        name=f'm342sa{i}'
        src=Image.open(P.parent/'mm7_m342'/'native'/(name+'.png')).convert('RGBA')
        src=src.crop(src.getchannel('A').getbbox())
        sprite=Image.new('RGB',(316,564),background)
        src=src.resize((round(522*src.width/src.height),522),Image.Resampling.NEAREST)
        sprite.paste(src,((sprite.width-src.width)//2,21),src)
        pic=photo(poses['Standing'],a,*sprite.size,(0,0,851),1838)[0]
        standing.extend([(sprite,name),(pic,'Standing fit')])
    grid(standing,4,folder/'standing.png')
    lineup=[]
    models={}
    heights={}
    for name in ['mm6_pfem','mm6_fmp','mm6_dru1','mm7_m352','mm7_m342','Astra']:
        own=name=='Astra'
        file=np.load(work/(('mm7_m342' if own else name)+'.npz'))
        q=poses['Standing'] if own else file['v'].copy()
        scale=float(file['scale'])
        opts=dict(mesh=tri if own else file['tri'],normals=normals if own else file['normals'])
        q=q-[0,0,min(q[:,2])]
        heights[name]=dict(mm=float(q[:,2].max()),scale=scale,units=float(q[:,2].max()*scale/1000))
        models[name]=(v if own else q,opts)
        pic=photo(q*scale/1000,0,263,540,(0,0,97),204,**(dict(mesh=tri) if own else opts))[0]
        lineup.append((pic,f"{name}     {heights[name]['units']:.2f}"))
    grid(lineup,6,folder/'lineup.png')
    stats['standing']=heights
    close=[]
    for distance in [1000,1500]:
        for pitch in [0,35]:
            for a in [-25,0,25]:
                for name in ('Astra','mm6_pfem','mm6_dru1','mm7_m352'):
                    q,opts=models[name]
                    center=[0,0,q[:,2].max()-130]
                    pic=photo(q,a,224,193,center,distance*.352,pitch,distance,**opts)[0]
                    close.append((pic,f"{name.split('_')[-1]}   {distance/1000:.1f}m    {pitch}°   {a:+}°"))
    grid(close,4,folder/'close.png')

def gates():
    stats['trials']=json.loads((work/'trials.json').read_text())
    stats['face_half_width_mm']=cuts()
    stats['within_material_including_creases']=fairing.angles(v,tri,fairing.pairs(v,tri,tags,set()))
    lengths=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=lengths/lengths[:,2:3]
    stats['ratios']=ratios.round(5).tolist()
    stats['folds']={}
    for row,c in zip(sections['folds'],[0,1,5,9,16,26,34]):
        x,y,z=v[row].T
        r=np.hypot(x/x.max(),(y-c)/(y.max()-c))*x.max()
        peaks=np.flatnonzero((r>=np.roll(r,1))&(r>np.roll(r,-1)))
        depths=[float(np.ptp(r[i:j])) for i,j in zip(peaks,peaks[1:])]
        stats['folds'][round(z.mean())]=dict(crests=len(peaks),median_mm=round(float(np.median(depths)),2),
                                             depths_mm=np.round(depths,2).tolist(),opening_mm=round(float(x[0]-x[-1]),2))
    stats['stage1b']=revision.checks()
    import profile_masks
    stats["revision2"]=profile_masks.check()
    misses=[i for i in points if i not in (6,7) and stats['views'][i]['iou']<.93]
    stats['head_iou_below_0.93']=misses
    (folder/'gate.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert all(stats['views'][i]['iou']>=.90 for i in range(1,5))
    for i in points:
        s=stats['views'][i]
        assert s['worst_pct']<=2.5 and s['landmarks']>=30
    assert np.abs(ratios-[.8244,.9071,1,.9415,.7684]).max()<=.035
    assert stats['triangles']<=12000 and 1600<=stats['material_triangles']['Hair']<=2400
    assert all(g['maximum_deg']<=35 for g in stats['dihedrals'].values())
    assert max(stats['attachment_sample_mm'].values())<1
    assert len(stats['components'])==4 and min(stats['component_volumes_m3'])>0
    assert all(stats[k]==0 for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                      'duplicate_triangles','zero_area','inconsistent','loose','self_intersections','floor_m'))
    assert abs(stats['standing']['Astra']['mm']/stats['standing']['mm7_m342']['mm']-1)<=.01
    assert len(stats['trials'])==16 and stats['trials']['Together']['hand_gap_mm']<=5
    assert all(t['crossings']==0 and t['head_error_mm']<.1 for t in stats['trials'].values())

    revision.validate(stats['stage1b'])
    # Run every geometry and pose check before surfacing a silhouette conflict.
    assert min(stats["revision2"]["bare_shoulder_mm"].values())>=25
    if misses:
        raise SystemExit('Stage 1 head IoU below 0.93 on '+', '.join(f"{i:02}" for i in misses)+'. See review/gate.json.')

if __name__=='__main__':
    masters()
    comparison()
    details()
    plates()
    gates()
