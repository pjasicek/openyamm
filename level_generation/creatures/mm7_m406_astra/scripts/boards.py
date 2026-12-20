"""Close-ups, game-scale checks and the disposable fitting armature."""
from photos import *
s=json.loads((W/'sections.json').read_text())
sword=np.load(W/'sword.npz')

def face_normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    return unit(np.cross(b-a,c-a))

def posed(name):
    if name=='rest':return surface
    d={**surface,**dict(np.load(W/f'{name}.npz'))}
    v=d['v']
    size=len(surface['v'])
    if len(v)>size:
        t=sword['tri']+size
        n=face_normals(v,t)
        d['n']=np.concatenate([d['n'],np.repeat(n[:,None],3,1)])
        d['tri']=np.vstack((d['tri'],t))
        d['color']=np.vstack((d['color'],np.tile([181,183,187],(len(t),1))))
        d['tags']=np.concatenate((d['tags'],np.full(len(t),'Blade')))
        d['steel']=np.r_[d['steel'],np.ones(len(t),bool)]
    return d

def neighbor(name):
    d=dict(np.load(W/f'{name}.npz'))
    v,t=d['v'],d['tri']
    _,ix=np.unique(v.round(2),axis=0,return_inverse=True)
    ix=ix.ravel()
    n=np.zeros_like(v)
    for k in t.T:np.add.at(n,ix[k],face_normals(v,t))
    d['n']=unit(n[ix])
    return d

def caption(im,title):
    pen=ImageDraw.Draw(im)
    pen.rectangle((0,0,im.width-1,26),fill='#242830')
    pen.text((10,5),title,font=ImageFont.truetype('DejaVuSans.ttf',14),fill='#f0eee7')
    return im

def board(name,cols,entries):
    ims=[]
    for title,d,angle,center,span,elev,w,h,opts in entries:
        im=background(photo(d,angle,w,h,center,span,elevation=elev,**opts)[0])
        ims.append(caption(im,title))
    sheet(ims,cols).save(R/(name+'.png'))
    print(name,flush=True)

def pairs(name,entries,w=380,h=400):
    board(name,len(entries),[(title+('   /   flat' if color else '   /   clay'),mesh,a,c,span,e,w,h,
          dict(color=color,**opts)) for color in [False,True] for title,mesh,a,c,span,e,opts in entries])

def arms():
    high,cut,out=map(posed,['high','cut','out'])
    pairs('arm_trials',[
       ('Raise',high,0,(0,0,1030),2220,0,{}),
       ('Follow-through',cut,9,(102,-60,880),1930,1,{}),
       ('Extension',out,0,(145,0,880),2120,0,{})],470,660)
    pairs('armholes',[
       ('Rest, front',surface,28,(183,0,1230),430,3,{}),
       ('Rest, rear',surface,151,(183,0,1230),430,3,{}),
       ('Side extension',out,32,(225,0,1255),440,-19,{}),
       ('Extension, rear',out,145,(225,0,1255),440,-16,{})],360,380)
    pairs('shoulder',[
       ('Raise, front',high,-16,(-202,0,1260),520,-6,{}),
       ('Raise, rear',high,-147,(-202,0,1260),520,-18,{}),
       ('Cut, front',cut,15,(-134,-90,1190),542,-4,{}),
       ('Cut, outer',cut,-80,(-134,-90,1190),542,-18,{})],360,380)

def hands():
    closed=posed('closed')
    for j,title in enumerate(['Left','Right']):
        ids=s['hands'][j]
        sign=1-2*j
        entries=[]
        for d,kind in [(surface,'open'),(closed,'closed')]:
            v=d['v'][ids]
            c=(v.min(0)+v.max(0))/2
            c[2]+=7
            t=d['tri']
            mask=np.isin(t,ids+sum(s['arms'][j][-5:],[])).all(1)
            for a,e in [(sign*28,17),(sign*208,-16),(sign*-56,5)]:
                entries.append((title+' '+kind,d,a,c,224 if d is surface else 204,e,dict(mask=mask)))
        board('gauntlet_'+title.lower(),3,[(label+('   /   flat' if color else '   /   clay'),
              mesh,a,c,span,e,295,312,dict(color=color,**opts)) for color in [False,True]
              for label,mesh,a,c,span,e,opts in entries])
    high=posed('high')
    pairs('grip',[(title,d,a,d['v'][s['hands'][1]].mean(0),254,e,{}) for title,d,a,e in [
        ('Front',closed,0,0),('Raised, front',high,0,0),('Raised, above',high,0,89),
        ('Thumb over index',closed,180,0)]],380,406)

def legs():
    step=posed('stride')
    pairs('step',[
        ('Stride, front',step,12,(0,0,585),1230,0,{}),
        ('Stride, side',step,91,(0,120,586),1390,0,{}),
        ('Front panel',step,45,(0,-115,670),713,0,{}),
        ('Rear panel',step,230,(0,20,670),713,0,{})],372,492)
    pairs('poleyn',[('Knee',surface,a,(139,13,518),310,9,{}) for a in [14,85,154]],342,385)

def portraits():
    up,down=map(posed,['lookLup','lookRdown'])
    pairs('look',[(label,mesh,a,c,550,0,{}) for label,mesh,a,c in [
        ('Left 60°, up 35°',up,0,(-34,-20,1450)),('Left side',up,82,(-34,-20,1450)),
        ('Right 60°, down 35°',down,0,(-44,-58,1470)),('Right side',down,-94,(-44,-58,1470))]],375,435)
    pairs('head_study',[('1 m',surface,0,(0,-15,1523),466,0,dict(distance=1000)),
                        ('1 m',surface,-36,(0,-15,1523),466,0,dict(distance=1000)),
                        ('35° above',surface,-30,(0,-15,1523),480,35,{})],420,514)
    board('flat',3,[(name,surface,a,(0,0,887),1910,3,405,675,dict(color=True))
                    for name,a in [('Front',0),('Back',180),('Three-quarter',-39)]])

def lineup():
    gua,peasant,old=map(neighbor,['mm6_gua','mm7_m352','mm7_m406'])
    board('lineup',4,[(name,d,0,(0,0,110000/scale),228000/scale,0,375,615,{})
           for name,d,scale in [('MM6 guard    107.27',gua,107.27),('MM7 peasant    105.74',peasant,105.74),
                           ('Installed    119',old,119),('Astra    119',surface,119)]])
    previous=Image.open(P.parent/'mm7_m352_astra/work/s4d/heads_native.png')
    chin=stats['landmarks_mm']['chin'][2]
    dome=surface['v'][surface['tri'][surface['tags']=='Dome'],2].max()
    tiles=[]
    for j,a in enumerate((0,-36)):
        tiles.append(previous.crop((240+j*320,0,320+j*320,76)))
        for flat in (False,True):
            im=background(photo(surface,a,80,76,(0,-15,(dome+chin)/2),
                                (dome-chin)*76/70,distance=4000,color=flat)[0])
            tiles.append(im)
    small=sheet(tiles,6)
    result=Image.new('RGB',(960,284),(49,54,63))
    result.paste(small,(240,38))
    result.paste(small.resize((960,152),Image.Resampling.NEAREST),(0,128))
    caption(result,'MM7 peasant     /     M406 clay     /     M406 flat        •        70 px head     /     2× below')
    result.save(R/'seventy.png')

if __name__=='__main__':
    for fn in (arms,hands,legs,portraits,lineup):
        if not sys.argv[1:] or fn.__name__ in sys.argv[1:]:fn()
