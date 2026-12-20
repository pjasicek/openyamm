"""Paired views of the preserved stage 1 and the revised A pose."""
from boards import *
from PIL import ImageOps
A=W/'s1'
out=R/'s1b'
out.mkdir(exist_ok=True)
old=dict(np.load(A/'surface.npz'))
def pairs_from_pics(name,views):
    ims=[]
    for path,title in ((A,'Before'),(R,'After')):
        for pic,crop in views:
            im=Image.open(path/(pic+'.png')).crop(crop)
            ims.append(caption(im,title))
    sheet(ims,len(views)).save(out/(name+'.png'))
def metrics():
    v=surface['v']
    g=s['legs'][0]
    def perimeter(i):
        p=v[g[str(i)]]
        return np.linalg.norm(p-np.roll(p,1,0),axis=1).sum()
    print('calf / ankle',perimeter(778),perimeter(944),perimeter(778)/perimeter(944))
    print('knee front',*[v[g[a][0],2]-v[g[b][0],2] for a,b in [('660','661'),('719','722')]])
    print('cape',np.ptp(v[s['bound'],0]),np.ptp(v[surface['tri'][surface['tags']=='Band'],0]))
    print('chest', v[s['chest'][4][5],0]*2,75*1.718*2,np.ptp(v[s['chest'][4][-4:]+s['chest'][4][:5],1]))
    for panel in s['panels']:
        a,b=panel[-1]
        y=abs(v[a,1])
        peaks=(y[1:-1]>y[2:])&(y[1:-1]>y[:-2])
        print('hem',np.ptp(y),sum(peaks),np.ptp(v[a,2]),np.linalg.norm(v[a]-v[b],axis=1).mean())
        assert sum(peaks)>=4 and np.ptp(y)>=15
    print('lames',[(v[b]-v[a])@s['basis'][1] for a,b in s['lames']])
    for w in [A,W]:
        print('IoU',[round(m['iou'],4) for m in json.loads((w/'views.json').read_text()).values()])
    m=stats['landmarks_mm']
    print('features',m['corner'][2]-m['seam'][2],m['lower'][1]-m['upper'][1],m['alar'][0]/m['eye'][0])
    face=v[surface['tri'][np.isin(surface['tags'],['Face','Beard','Lip','Nostril','Brow'])]]
    for z,ref in [(1485,348),(1434,328),(1410,286)]:
        p=face.reshape(-1,3)
        q=np.roll(face,1,1).reshape(-1,3)
        k=(p[:,2]>z)!=(q[:,2]>z)
        a,b=p[k],q[k]
        section=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
        widths=[np.ptp(section[section[:,1]<=section[:,1].min()+d,0]) for d in [40,55,70]]
        assert max(abs(3.15*np.array(widths)/ref-1))<.06
        print(z,widths,ref/3.15)
    assert perimeter(778)>=1.18*perimeter(944)
metrics()
sheet([caption(background(photo(d,a,380,328,(0,-15,1445),325,elevation=6)[0]),title)
       for d,title in [(old,'Before'),(surface,'After')] for a in (0,-85,180)],3).save(out/'cape.png')
pairs_from_pics('portrait',[('head_study',(55,739,365,989)),('head_study',(480,739,790,989)),('clay_08',(120,578,430,828))])
pairs_from_pics('legs',[('flat',(67,359,337,669)),('clay_03',(165,552,435,862)),('flat',(473,359,743,669))])
pairs_from_pics('gaps',[('poleyn',(20,52,320,314)),('step',(30,160,330,422)),('flat',(57,412,357,674))])
pairs_from_pics('hands',[('gauntlet_right',(0,0,295,312)),('gauntlet_right',(590,624,885,936)),('gauntlet_right',(0,936,295,1248))])
ims=[]
for title,d in [('Before',old),('After',surface)]:
    for angle in [0,90,180]:
        im=background(photo(d,angle,248,338,(0,0,940),2010,distance=4000,elevation=7)[0])
        ims.append(caption(im,title+'    4 m'))
sheet(ims,3).save(out/'cloth.png')
pairs_from_pics('drape',[('clay_01',(121,183,479,572)),('clay_03',(115,183,473,572)),('flat',(25,94,383,483))])
hd=background(reference(6)[0]).crop((160,208,1094,1150)).resize((338,340))
peasant=neighbor('mm7_m352')
ims=[caption(hd,'Master 06'),caption(background(photo(peasant,0,338,340,(0,-8,1531),300,1000)[0]),'MM7 peasant')]
for flat in [False,True]:
    ims.append(caption(background(photo(surface,0,338,340,(0,-15,1507),300,1000,color=flat)[0]),'Flat' if flat else 'Clay'))
sheet(ims,4).save(out/'metre.png')
tiny=Image.open(R/'seventy.png').crop((240,38,480,114))
row=Image.new('RGB',(320,76))
row.paste(background(reference(6)[0]).crop((194,272,1060,1095)).resize((80,76)),(0,0))
row.paste(tiny,(80,0))
result=Image.new('RGB',(960,346),(49,54,63))
result.paste(row,(320,34))
result.paste(row.resize((960,228),Image.Resampling.NEAREST),(0,118))
caption(result,'Master 06    /    Peasant    /    Guard clay    /    Guard flat      •      70 px, 3× below')
result.save(out/'native.png')
