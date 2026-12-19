"""Fixed half-open sample boxes in the lead's 1600x900 MM6 tour."""
import colorsys, json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

P=Path(__file__).resolve().parents[1]
src=P/'review/ingame'
out=P/'review/s4b'
# Individual clear rectangles on the curved ring avoid both the sky and its opening.
boxes={
'A':dict(cheek=[1254,465,1271,479],hair=[1237,443,1260,453],
         cuff=[1403,575,1423,593],shaft=[1464,501,1471,558],
         ring=[[1464,426,1474,429],[1452,436,1458,441],[1481,436,1487,441],[1464,447,1474,451]],
         hand=[1430,577,1458,590],belt=[1228,619,1260,629],
         wood=[1462,701,1468,750],bib=[1223,523,1256,541],tunic=[1244,567,1281,603]),
'B':dict(cheek=[[787,465,797,476],[805,465,815,476]],hair=[782,438,790,446],
         cuff=[925,575,943,593],shaft=[971,501,978,558],
         ring=[[970,426,980,429],[959,436,963,441],[988,436,992,441],[970,447,980,450]],
         hand=[947,577,967,590],belt=[765,619,783,629],
         wood=[971,701,977,749],bib=[747,524,778,541],tunic=[777,567,821,603]),
'C':dict(cheek=[331,450,347,461],hair=[333,418,345,424],
         cuff=[449,561,461,577],shaft=[479,484,485,547],
         ring=[[477,410,486,413],[465,421,469,427],[494,421,498,427],[476,432,486,436]],
         hand=[465,562,475,575],belt=[299,605,306,615],
         wood=[480,684,485,755],bib=[284,518,310,532],tunic=[300,550,340,585],
         trousers=[[303,816,324,832],[377,805,396,828]],boots=[[294,859,313,883],[376,859,392,883]])}
crops={
'A':[(1218,412),(1380,536),(1387,406),(1194,588),(1383,660),(1098,608)],
'B':[(720,412),(886,536),(885,406),(719,588),(891,660),(638,605)],
'C':[(254,398),(393,521),(394,391),(251,575),(394,640),(159,592)]}
def rects(v):
    return [v] if isinstance(v[0],int) else v
def measure(run):
    im=np.asarray(Image.open(src/run/'01-close.png').convert('RGB'))
    assert im.shape==(900,1600,3)
    result={}
    for tier,regions in boxes.items():
        row=result[tier]={}
        for name,box in regions.items():
            samples=[]
            for x,y,r,b in rects(box):
                assert x>=810 or r<=790 or b<=440 or y>=461
                samples.append(im[y:b,x:r].reshape(-1,3))
            a=np.concatenate(samples)
            rgb=a.mean(0)
            h,s,_=colorsys.rgb_to_hsv(*(rgb/255))
            lum=a@[.2126,.7152,.0722]
            row[name]=dict(rgb=rgb.round(2).tolist(),Y=round(float(lum.mean()),2),
                           hue=round(h*360,2),sat=round(s,4),sd=round(float(lum.std()),2))
            print(tier,name,*np.rint(rgb).astype(int),*list(row[name].values())[1:])
    (out/(run+'.json')).write_text(json.dumps(result,indent=2)+'\n')

def check_final():
    base,trial,final=[json.loads((out/f'{run}.json').read_text()) for run in ('after','test2','after2')]
    assert trial==final
    for t,r in final.items():
        def check(part,y,h,s):
            for key,limits in zip(('Y','hue','sat'),(y,h,s)):
                value=r[part][key]
                assert limits is None or limits[0]<=value<=limits[1],(t,part,key,value)
        check('cheek',{'A':(140,152),'B':(115,125)}.get(t),(18,23),(.43,.48))
        check('hair',(92,104),(28,33),(.48,.55))
        check('belt',(85,105),None,(.5,.6))
        for part,y in [('cuff',(130,155)),('shaft',(100,125)),('ring',(110,150))]:
            check(part,y,(36,44),(.52,.65))
    for part in ('trousers','boots'):
        assert .90<=final['C'][part]['Y']/base['C'][part]['Y']<=.92

def sheet(rows,labels,origins,name):
    assert len(rows)==len(origins)
    w,h=160,110
    bg='#252a31'
    font=ImageFont.truetype('DejaVuSans.ttf',16)
    im=Image.new('RGB',(3*w*4,(4*h+30)*len(origins)),bg)
    for i,run in enumerate(labels):
        img=Image.open(src/run/'01-close.png')
        for j,(x,y) in enumerate(origins):
            ox,oy=i*w*4,j*(4*h+30)
            label=f'{rows[j]}    {run}'
            ImageDraw.Draw(im).text((ox+12,oy+4),label,font=font,fill='#ffe1a0')
            im.paste(img.crop((x,y,x+w,y+h)).resize((w*4,h*4),Image.Resampling.NEAREST),(ox,oy+30))
    im.save(out/name)
if __name__=='__main__':
    (out/'boxes.json').write_text(json.dumps(boxes,indent=2)+'\n')
    for run in sys.argv[1:]:
        if run=='sheets':
            check_final()
            runs=['before','after','after2']
            for t,origins in crops.items():
                rows=[f'{t}    {r}' for r in ('Face','Grip and cuff','Staff head','Belt','Wood','Free hand')]
                sheet(rows[:3],runs,origins[:3],t+'.png')
                sheet(rows[3:],runs,origins[3:],t+'-details.png')
            sheet(['C    Trousers and boots'],runs,[(258,790)],'legs.png')
            sheet([f'{t}    Face' for t in 'ABC'],['after2','lod2b','lod3b'],
                  [crops[t][0] for t in 'ABC'],'distance.png')
            for level in (2,3):
                shutil.copyfile(src/f'lod{level}b/01-close.png',out/f'lod{level}.png')
        else:measure(run)
