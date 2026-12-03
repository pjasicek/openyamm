from common import *
from PIL import Image,ImageDraw,ImageOps,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def sheet(items,path,cols=2,w=620,h=340):
    canvas=Image.new('RGB',(cols*w,(h+24)*((len(items)+cols-1)//cols)),(31,35,39))
    draw=ImageDraw.Draw(canvas)
    for i,(label,file) in enumerate(items):
        if not file.exists():continue
        img=ImageOps.contain(Image.open(file).convert('RGB'),(w,h))
        x=i%cols*w;y=i//cols*(h+24)
        canvas.paste(img,(x+(w-img.width)//2,y+24))
        draw.text((x+8,y+2),label,font=font,fill='white')
    canvas.save(path)
if __name__=='__main__':
    shots=P/'review/shots'
    for label,tier in zip(['Shade','Specter','Ghost'],'abc'):
        sheet([(label+' · '+role,shots/(tier+'_'+role+'.png')) for role in ['standing','walk','attack','hit']],P/f'review/{tier}.jpg')
    for role in ['Walking','Death','Attack']:
        sheet([(f'Specter · {role} {f}%',shots/f'b_{role}_{f}.png') for f in [0,16,32,50,68,84,100]],P/f'review/{role}.jpg',cols=3,w=470,h=245)

    sheet([(f'LOD {i} · {role}',shots/f'lod{i}_{role}.png') for i in [1,2,3] for role in ['rest','attack','claws','corpse']],P/'review/distant.jpg',cols=4,w=405,h=230)
    sheet([('Specter · '+v,shots/('b_'+v+'.png')) for v in ['hood','hood_back','claws','corpse']],P/'review/details.jpg',cols=2,w=620,h=340)
    for place in ['out','in']:
        paths=[(v+' · '+role,P/f'review/game/{v}/{place}/{role}.png') for role in ['standing','walking','attack','hit','death','dead'] for v in ['before','candidate']]
        sheet(paths,P/f'review/game/{place}.jpg',cols=2,w=640,h=360)
    sheet([(f'LOD {i} · {role}',P/f'review/game/candidate/out/lod{i}-{role}.png')
           for i in range(4) for role in ['standing','dead']],P/'review/game/lods.jpg',cols=2,w=540,h=300)
    sheet([(f'{px} px switch · LOD {n}',P/f'review/game/candidate/switch/switch{i}-lod{n}.png')
           for i,px in enumerate([450,180,72],1) for n in (i-1,i)],P/'review/game/switch.jpg',cols=2,w=800,h=450)
    # Keep one image pixel per audit pixel. Pick the view with the largest silhouette change at each switch.
    sizes=(450,180,72)
    gallery=Image.new('RGB',(960,sum(sizes)+3*42),(40,43,48))
    draw=ImageDraw.Draw(gallery);top=0
    for level,size in enumerate(sizes,1):
        views=[]
        for view in ('front','q34','side'):
            imgs=[Image.open(P/f'review/switch/lod{lod}_{view}.png').convert('RGBA').resize((size,size),Image.Resampling.LANCZOS) for lod in (level-1,level)]
            am,bm=[np.asarray(im)[...,3]>127 for im in imgs]
            views.append((np.count_nonzero(am^bm)/np.count_nonzero(am|bm),view,imgs))
        diff,view,pair=max(views,key=lambda x:x[0])
        draw.text((10,top+5),f'{size} px   {view}   LOD {level-1} / LOD {level}   {diff*100:.1f}% changed outline',font=font,fill='white')
        for col,im in enumerate(pair):
            gallery.paste(im,(col*480+(480-size)//2,top+29),im)
        top+=size+42
    gallery.save(P/'review/switch/at-distance.png')
