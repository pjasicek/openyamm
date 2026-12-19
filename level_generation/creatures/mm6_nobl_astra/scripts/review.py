"""Close-ups, sprite comparisons and range-of-motion proofs."""
from details import *
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)

def label(im,legend):
    panel=Image.new('RGB',(im.width,im.height+30),(37,42,49))
    panel.paste(im)
    ImageDraw.Draw(panel).text((12,im.height+6),legend,font=font,fill=(229,232,236))
    return panel

def frame(m,a,w,h,c,span,txt='',**kw):
    im=background(photo(m,a,w,h,c,span,**kw)[0])
    return label(im,txt) if txt else im

def without(m,*names):
    keep=np.ones(len(m['tri']),bool)
    ids=m['tri'][:,0]
    for name in names:
        a,b=s[name]
        keep&=(ids<a)|(ids>=b)
    return keep

def details():
    from PIL import ImageOps
    sheet([label(ImageOps.expand(im,(2,0),fill=(37,42,49)),side+'    /    '+view)
           for side,sign,closed in [('Left',1,False),('Right',-1,False),('Grip',-1,True)]
           for view,im in zip(('Back','Palm','Thumb'),hand(sign,closed))],3).save(R/'hands.png')
    sheet([frame(surface,145,470,800,(0,0,850),1790,mask=without(surface,*h))
           for h in [[],['back']]],2).save(R/'back.png')
    pics=[]
    for a,c,span,e,txt in [(19,(170,0,353),535,3,'Knee and greave'),(62,(185,-46,107),325,9,'Instep and heel'),
                            (6,(27,-90,1026),415,6,'Waist and sword belts'),(20,(0,-82,1390),319,5,'Clasp, cord and pendant'),
                            (109,(162,66,706),820,4,'Scabbard   /   cape removed'),(50,(188,-24,974),300,40,'Throat at left hip')]:
        pics.append(frame(surface,a,374,418,c,span,txt,elevation=e,mask=without(surface,'back') if a==109 else None))
    sheet(pics,3).save(R/'details.png')
    sword=posed('sword')
    sword['v']=sword['v'][:,[0,2,1]]*[1,-1,1]
    sword['n']=sword['n'][:,:,[0,2,1]]*[1,-1,1]
    sheet([frame(sword,a,330,880,c,span) for a,c,span in
           [(0,(0,0,331),960.0),(63,(0,0,331),960),(23,(0,0,98),715)]],3).save(R/'sword.png')

def compare():
    faces=[]
    for d in (1000,1500):
        for k,name,c in [('pmn2','Mage',(10,-98,1680)),('stand','Swordsman',(0,12,1584)),('cle','Cleric',(0,-61,1477))]:
            for a in [-25,0,25]:
                faces.append(frame(posed(k),a,288,288,c,d*.315,f'{name}    /    {d/1000:.1f} m    /    {a}°',distance=d))
    sheet(faces,3).save(R/'close.png')
    pair=[]
    for i,angle in enumerate([0,-47]):
        src=Image.open(P.parent/f'mm6_nobl/native/noblsta{i}.png').convert('RGBA')
        src=src.crop(src.getbbox())
        sprite=src.resize((round(600*src.width/src.height),600),Image.Resampling.NEAREST)
        canvas=Image.new('RGBA',(430,640))
        canvas.paste(sprite,((430-sprite.width)//2,20))
        pair.append(label(background(canvas),f'noblsta{i}'))
        pair.append(frame(posed('stand'),angle,430,640,(0,0,850),1813,'Trial stance'))
    sheet(pair,4).save(R/'standing.png')
    crew=[('gua','Guard',107.27),('pmn2','Mage',99.944016),('cle','Cleric',110.),('figc','Fighter',126.027899),
          ('pman_v2','Peasant',101.19956),('nobl','Installed',109.874099),('stand','Astra',109.874099)]
    lineup=[]
    metres=[]
    for k,name,scale in crew:
        obj=posed(k)
        center=(obj['v'][:,0].max()+obj['v'][:,0].min())*.5
        metres.append(frame(obj,0,242,494,(center,0,952),2050,f'{name}    /    {obj["v"][:,2].max()/1000:.3f} m'))
        obj['v']*=scale/1000
        center=(obj['v'][:,0].max()+obj['v'][:,0].min())*.5
        lineup.append(frame(obj,0,242,494,(center,0,114),246,f'{name}    /    {obj["v"][:,2].max():.1f} units'))
    sheet(lineup+metres,len(crew)).save(R/'lineup.png')

def trials():
    tiles=[]
    for key in ('out','across'):
        m=posed(key)
        for omit in (False,True):
            for a in [0,-65,159]:
                tiles.append(frame(m,a,438,335,(-138,-46,1338),545,
                    key.capitalize()+('   /   exposed' if omit else '   /   dressed')+f'   /   {a}°',
                    mask=without(m,'back','shoulders','clasp') if omit else None))
    sheet(tiles,3).save(R/'shoulder.png')
    sheet([frame(posed(k),a,440,488,c,span,label) for k,label,c,span,a in [
        ('out','Abduction',(-351,0,1540),1540,0),('across','Cross-body reach',(0,-255,1330),1000,-27),
        ('elbow','Elbow   /   110°',(-198,-112,1280),920,-72),
        ('knee','Knee   /   100°',(-42,207,569),1160,-86),('kneel','Both knees',(0,326,653),1560,-63),
        ('bow','Trunk   /   70°',(0,98,775),1780,90)]],3).save(R/'motion.png')
    angles=[]
    for yaw in [-60,60]:
        for view in (0,-125*np.sign(yaw)):
            for pitch in [-35,0,35]:
                m=posed(f'look_{yaw}_{pitch}')
                angles.append(frame(m,view,300,335,(0,30,1558),430,f'Yaw {yaw}°    /    pitch {pitch}°'))
    sheet(angles,3).save(R/'turn.png')

if __name__=='__main__':
    details()
    compare()
    trials()
