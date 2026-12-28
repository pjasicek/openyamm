"""Read the actual GLBs. Old on the left, new on the right, no pose transfer."""
from posed import board,fast
from texture import *
import texture
from PIL import ImageDraw,ImageFont
from functools import lru_cache

def use(path):
    texture.file=Glb(path)
    texture.doc=texture.file.d
    for func in (maps,image,geometry,points):func.cache_clear()
@lru_cache(None)
def points(level,c,f):
    m=texture.file
    return m.verts(level,m.pose(m.frame(c,f/30))[0])
def pic(level,c,f,r,a,e,at,size,N,d=None,ss=2):
    return render(points(level,c,f),a,e,at,size,N,d,ss,level,r)
def tier_board():
    board('tiers',[(pic(0,'Standing',0,i,a,5,[0,.87,0],1.9,665).crop((147,0,518,665)),
                    f'{name}   {a}°') for i,name in enumerate(['Ghast','Ghoul','Revenant']) for a in (0,-45,-90,180)],4)

def tiers():
    for dist in [1,3]:
        board('faces_'+str(dist)+'m',[(pic(0,'Standing',0,i,a,2,[0,1.56,.035],.432,476,dist),
                f'{name}   {dist} m   {a}°') for i,name in enumerate(['Ghast','Ghoul','Revenant']) for a in [0,-42,-90,180]],4)
    comparators=[]
    for model in ['mm7_m422_opus','mm7_m470_astra','mm7_m154_opus']:
        if model==P.name:
            sheet=Image.open(OUT/'faces_1m.png')
            row=[sheet.crop((i*476,24,(i+1)*476,500)) for i in range(3)]
        else:
            sheet=Image.open(C/model/'review/stop_b/heads.png')
            row=[sheet.crop((i*640,0,(i+1)*640,640)).resize((476,476),Image.Resampling.LANCZOS) for i in range(3)]
        comparators.extend((pic,model+('   1 m' if model==P.name else '   accepted reference')) for pic in row)
    board('head_reference',comparators,3)
    tier_board()
    board('feet',[(pic(0,'Standing',0,0,a,16,[s*.17,.104,.074],.47,396),f'{side} foot  {a}°')
           for side,s in SIDES for a in (s*42,s*92,180)],3)
    board('back',[(pic(0,c,f,r,a,3,at,size,512),f'{c} f{f}   {a}°') for c,f,at,size in [
        ('Standing',0,[0,1.25,0],1.17),('Standing',0,[0,.603,0],1.21),
        ('Attack',13,[0,1.15,0],1.40)] for r,a in enumerate((180,133,-120))],3)
    board('fall_mane',[(pic(l,c,f,0,ang,8,[0,.17,-1.03],.94,400),f'LOD{l}   {c} f{f}   {ang}°')
           for c,f,ang in [('Death',16,112),('Dead',0,164),('Dead',0,99)] for l in range(4)],4)
    board('silhouette',[(pic(l,'Standing',0,0,ang,0,[0,.86,0],1.85,n,ss=3).resize((384,384),Image.Resampling.NEAREST),
                f'LOD{l}   {ang}°   {n}px') for n in (96,200) for ang in [0,-90] for l in range(4)],4)
    cells=[]
    for c,f,angle,at,size in [('Standing',0,0,[0,.86,0],1.89),('Running',8,60,[0,.84,0],2.08),
                              ('Attack',19,35,[0,1,.41],2.2),('Death',16,105,[0,.56,-.39],2.41)]:
        for l in range(4):
            x=points(l+4,c,f)
            faces=geometry(l+4,0)[0]
            conv=lambda p: A(p)[...,[0,2,1]]*[1,-1,1]
            im=fast.draw(conv(x),faces,np.ones((len(faces),3))*.75,angle,4,conv(at),size,384)
            cells.append((Image.fromarray((im*255).astype('u1')),f'Shadow {l}   {len(faces)} tris   {c} f{f}'))
    board('shadows',cells,4)
    pairs=[]
    for clip,frame,at,size,ang in [('Standing',0,[0,.86,0],1.90,0),('Standing',0,[0,.86,0],1.90,-90),
                                 ('Standing',0,[0,.86,0],1.90,180),('Attack',19,[0,1,.41],2.2,-37)]:
        for i in range(4):
            for name,path in [('B',W/'before_b2/mm7_m470.glb'),('B2',MODEL)]:
                use(path)
                f=geometry(i+4,0)[0]
                v=points(i+4,clip,frame)
                n=[256,192,96,64][i]
                im=fast.draw(conv(v),f,np.full((len(f),3),.75),ang,3,conv(at),size,n)
                im=Image.fromarray((im*255).astype('u1'))
                card=Image.new('RGB',(333,605),(53,58,66))
                card.paste(im,((333-n)//2,(267-n)//2))
                card.paste(im.resize((333,333),Image.Resampling.NEAREST),(0,272))
                pairs.append((card,f'{name}   S{i}   {clip}  {ang}°   {n}px'))
    board('shadow_pairs',pairs,8)
def stats(a,b):
    x,y=[np.asarray(im.convert('RGB')).astype('f4') for im in (a,b)]
    m,n=[(abs(q-[89,95,103]).max(2)>3) for q in (x,y)]
    delta=abs(x-y)[m|n].mean(1)
    return [delta.mean(),np.percentile(delta,99),100*(m&n).sum()/(m|n).sum()]
def comparisons():
    old=W/'before_b2/mm7_m470.glb'
    shots={}
    cases=[('Standing',0,0,0),('Standing',0,-90,1),('Standing',0,180,2),('Attack',19,-45,0),
           ('Running',7,-72,1),('Death',16,106,2)]
    def titles(c,f,a):return f'{c}   f{f}   {a}°'
    log=(OUT/'differences.tsv').open('w')
    print('comparison level pose angle tier mean_abs p99 IoU_percent',file=log)
    for name,path in [('old',old),('new',MODEL)]:
        use(path)
        for l,N in enumerate([0,500,200,80]):
            if not l:continue
            for c,f,a,tier in cases:
                fr=f
                at,size=([0,.48,-.36],2.47) if c=='Death' else ([0,1,.36],2.23) if c=='Attack' else ([0,.86,0],1.92)
                px=round(N*size/1.82)
                for level in [l-1,l]:
                    im=pic(level,c,fr,tier,a,3,at,size,px,ss=2 if px>=320 else 3)
                    shots[name,l,level,c,a]=im
                print(name,l,c,a,tier,*[round(float(x),3) for x in stats(shots[name,l,l-1,c,a],im)],file=log)
                if name=='new':
                    print('old-to-new',l,c,a,tier,*[round(float(x),3) for x in stats(shots['old',l,l,c,a],im)],file=log)
    log.close()
    switches=[]
    for l,N in enumerate([0,500,200,80]):
        if not l:continue
        views=[]
        for c,f,a,tier in cases:
            for name in ['old','new']:
                im=shots[name,l,l,c,a]
                fr=f
                side=max(720,round(N*2.22))
                top=max(N+70,im.height+12)
                card=Image.new('RGB',(side,side+top),(47,53,60))
                card.paste(im,((side-im.width)//2,(top-im.height)//2))
                factor=3 if N<500 else 1.65
                crop=im.resize((round(im.width*factor),)*2,Image.Resampling.NEAREST)
                tile=Image.new('RGB',(side,side),(89,95,103))
                tile.paste(crop,((side-crop.width)//2,(side-crop.height)//2))
                card.paste(tile,(0,top))
                views.append((card,f'{name} LOD{l}   {titles(c,fr,a)}    {N}px and ×{factor}   tier {"ABC"[tier]}'))
            if c in ('Standing','Attack') and a in (0,-45):
                for level in (l-1,l):
                    im=shots['new',l,level,c,a]
                    tile=Image.new('RGB',(700,700),(89,95,103))
                    tile.paste(im,((700-im.width)//2,(700-im.height)//2))
                    switches.append((tile,f'LOD{level}   {titles(c,f,a)}   {N}px'))
        board('lod'+str(l),views,4)
    board('nominal',switches,4)
    board('levels',[(pic(l,c,f,t,a,6,at,size,460),f'LOD{l}   {titles(c,f,a)}')
        for c,f,t,a,at,size in [('Standing',0,0,0,[0,.86,0],1.94),('Standing',0,1,95,[0,.86,0],1.94),
             ('Standing',0,2,180,[0,.86,0],1.94),('Attack',19,0,-38,[0,1,.37],2.26),
             ('Running',8,1,72,[0,.86,0],2.13),('Death',16,2,109,[0,.57,-.39],2.41)] for l in range(4)],4)
if __name__=='__main__':
    tiers()
    print('tiers',flush=True)
    comparisons()
