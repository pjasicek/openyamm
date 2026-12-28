"""Pair archived and current engine captures, with the time order preserved."""
from view import *
R=P/'review/ingame';base=D/'game'
def sheet(name,pairs,w=900):
    h=w*9//16
    out=Image.new('RGB',(2*w,len(pairs)*(h+28)),bg)
    for j,(title,left,right) in enumerate(pairs):
        for i,path in enumerate((left,right)):
            im=Image.open(path).convert('RGB')
            out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(w*i,j*(h+28)+28))
            draw(out,w*i+12,j*(h+28)+4,title[i],16,gold)
    out.save(D/(name+'.jpg'),quality=96,subsampling=0)
if D.name=='stopB3':
    faces=Image.new('RGB',(3*294,4*324),bg)
    for i,place in enumerate(('day','dungeon')):
        old=P/'review/stopB2/game'/place
        sheet(place,[(['STOP B2    /    '+f,'STOP B3    /    '+f],old/f,base/place/f)
                     for f in ('01-close.png','02-near.png','03-mid.png')],1200)
        for j,(version,root) in enumerate([('B2',old),('B3',base/place)]):
            pic=np.asarray(Image.open(root/'01-close.png').convert('RGB'),float)
            assert pic.shape==(900,1600,3)
            top=357 if place=='day' else 312
            for k,(tier,u) in enumerate(zip('CBA',(325,800,1278))):
                face=pic[top:top+41,u-15:u+15].reshape(-1,3)
                # Same unmodified exposure and scale for the two tours.
                row=i*2+j
                tile=Image.fromarray(pic[top-36:top+62,u-49:u+49].astype('u1'))
                faces.paste(tile.resize((294,294),Image.Resampling.NEAREST),(294*k,row*324+29))
                draw(faces,294*k+10,row*324+5,f'{version}   /   {place}   /   {tier}   /   3×',15,gold)
                print(version,place,tier,'face mean RGB',face.mean(0).round(2),
                      'median luma',round(np.median(face@[.27,.63,.1]),2))
    faces.save(D/'game_faces.png')
    sys.exit(0)
for label,old in [('day',R/'before'),('dungeon',base/'dungeon_before')]:
    sheet(label,[(['Installed    /    '+f,'Candidate    /    '+f],old/f,base/label/f) for f in ['01-close.png','02-near.png','03-mid.png']],1072)
sheet('game_levels',[(['Forced LOD 2','Forced LOD 3'],base/'lod2'/f,base/'lod3'/f) for f in ['01-close.png','02-near.png','03-mid.png']]+[
    (['Swordsman and zombies','Look toward player'],base/'reference/01-close.png',base/'look/look_03.png')])
for section in ['death','approach','fight']:
    items=[]
    for i in [1,3,5,7,10,12]:
        key=f'{section}_{i:02d}.png'
        items.append((['Installed    /    '+key,'Candidate    /    '+key],R/'before_fight'/key,base/'fight'/key))
    sheet('game_'+section,items,816)

baseline=P/'review/stopB/game'
sheet('game_skin',[(['STOP B    /    '+place+'    /    '+f,'STOP B2    /    '+place+'    /    '+f],
                   baseline/place/f,base/place/f) for place in ['day','dungeon'] for f in ['01-close.png','02-near.png']],1104)
