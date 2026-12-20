"""Native screenshot samples. Box bounds are left, top, right, bottom with the last two excluded."""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

review = Path(__file__).resolve().parents[1]/'review'
dest = review/'s4c'
game = review/'ingame'
tiers = ['Red · Adventurer','Blue · Guard','Green · Swordsman']
# Both shots use the same camera. The two outside actors turn away in opposite directions.
close = [
    [(299,433,308,437),(318,433,331,437)],
    [(786,433,797,437),(807,434,818,437)],
    [(1274,433,1286,437),(1297,434,1305,437)]]
cheeks = [
    [(300,441,305,447),(321,441,330,447)],
    [(785,441,793,447),(811,441,819,447)],
    [(1272,441,1281,447),(1297,441,1302,447)]]
# Each pair gives the centres of the two openings. The eyes move during the fidget.
look = [
    [(403,526,432,525),(814,524,839,528),(1174,525,1203,526)],
    [(407,523,436,522),(774,518,798,516),(1172,522,1201,523)],
    [(404,526,432,525),(791,526,817,526),(1173,524,1202,525)],
    [(407,523,436,522),(789,521,814,521),(1172,522,1201,523)]]

def boxes(shot,i,baseline=False):
    if shot=='portrait':
        return [(751,432,790,442),(828,433,866,443)],[(741,451,769,470),(845,451,871,470)]
    if shot.startswith('look'):
        x,y,u,v = look[int(shot[-1])-1][i]
        # The blue guard is two pixels farther right during this capture of Fidget.
        if shot=='look_02' and i==1 and not baseline:
            x,u = x+2,u+2
        # Stay directly under the eyes. The outside edge of the cheek meets the mail.
        return ([(a-7,b-2,a+7,b+2) for a,b in [(x,y),(u,v)]],
                [(x-6,y+8,x+4,y+16),(u-4,v+8,u+6,v+16)])
    return close[i],cheeks[i]

def sample(im,shot,tier,baseline=False):
    results = []
    for eye,cheek in zip(*boxes(shot,tier,baseline)):
        patch,skin = [np.asarray(im.crop(box))@[.2126,.7152,.0722] for box in (eye,cheek)]
        bright = np.sort(patch.ravel())[-int(np.ceil(patch.size*.1)):].mean()
        third = patch.shape[1]//3
        pupil = patch[:,third:-third].min()
        results.append(dict(eye=eye,cheek=cheek,top10=bright,skin=skin.mean(),ratio=bright/skin.mean(),
                            pupil=pupil,peak=patch.max(),edges=[patch[:,:third].mean(),patch[:,-third:].mean()]))
    return results

def photo(run,shot):
    if shot.startswith('look'):
        path = game/(run+'_look')/(shot+'.png')
    else:
        folder = run+'_'+shot if shot!='close' else run
        if shot=='portrait' and run=='s4bfinal':folder='s4bportrait'
        path = game/folder/'01-close.png'
    return Image.open(path).convert('RGB')

shots = ['close','clear','look_01','look_02','look_03','look_04','lod1','portrait']
def collect(run):
    records = {}
    for shot in shots:
        images = [photo(r,shot) for r in ('s4bfinal',run)]
        records[shot] = {}
        for i in ([1] if shot=='portrait' else range(3)):
            before,after = [sample(im,shot,i,j==0) for j,im in enumerate(images)]
            records[shot][tiers[i]] = dict(s4b=before,s4c=after)
            def fmt(pair):
                return ' '.join(f"{r['ratio']:.3f}" for r in pair)
            print(shot,tiers[i],fmt(before),'->',fmt(after),
                  'peak',*(round(r['peak']/r['skin'],3) for r in after),
                  'pupil',*(round(r['pupil']) for r in after))
    (dest/'measurements.json').write_text(json.dumps(records,indent=2)+'\n')
    return records

ink = '#151c23'
gold,ice,green = '#efc887','#c4d2e0','#a2e3ce'

def label(image,x,y,text,color=ice,size=17):
    font = ImageFont.truetype('DejaVuSans.ttf',size)
    ImageDraw.Draw(image).text((x,y),text,fill=color,font=font,anchor='lt')

def zoom(tile,n=3):
    return tile.resize((tile.width*n,tile.height*n),Image.Resampling.NEAREST)

def maps():
    root = review.parent
    paint = 'm406_head_basecolor.png'
    sheet = Image.new('RGB',(1080,1104),ink)
    for i,(name,source,n) in enumerate([
        ('Meshy return   /   4K',root/'meshy/head/texture_urls_0_base_color.png',4),
        ('Stage 4b   /   1K',root/'textures/s4b'/paint,1),
        ('Stage 4c   /   1K',root/'textures/s4c'/paint,1)]):
        tile = Image.open(source).crop((747*n,63*n,825*n,323*n)).transpose(Image.Transpose.ROTATE_90)
        label(sheet,20,18+i*368,name,[ice,gold,green][i],20)
        sheet.paste(zoom(tile,4//n),(20,48+i*368))
    sheet.save(dest/'atlas.png')

def panels(run,records):
    user = Image.open(review/'user/eyes_20261219.png').convert('RGB')
    marks = Image.new('RGB',(1152,1580),ink)
    label(marks,22,18,'S4c     /     Yellow eyes     ·     Cyan cheeks     /     Native samples shown at 5×',gold,21)
    for row,shot in enumerate(shots):
        images = [photo(r,shot) for r in ('s4bfinal',run)]
        if shot=='portrait':
            sheet = Image.new('RGB',(798,1200),ink)
            for j,(im,center,title) in enumerate(zip([user,*images],[(161,129),(806,437),(806,437)],
                                                       ['Player screenshot','Stage 4b','Stage 4c'])):
                x,y = center
                label(sheet,24,20+396*j,title+'    /    3×',[gold,ice,green][j],22)
                tile = im.crop((x-125,y-46,x+125,y+66))
                sheet.paste(zoom(tile),(24,56+396*j))
            sheet.save(dest/'portrait.png')
            break
        title = dict(clear='Close without HUD',close='Close',lod1='Forced LOD1').get(shot,shot.replace('_',' ').capitalize())
        sheet = Image.new('RGB',(1106,1284),ink)
        label(sheet,20,16,'M406     /     Emerald Island     /     '+title,gold,24)
        label(sheet,20,59,'Player screenshot   ·   1×')
        sheet.paste(user,(20,90))
        label(sheet,20,490,'Game captures   ·   1×',gold,19)
        label(sheet,20,521,'Stage 4b')
        label(sheet,195,521,'Stage 4c',green)
        label(sheet,20,1158,'Numbers give eye / cheek luma.',ice,17)
        label(sheet,20,1190,'Mean of the brightest 10% of each eye.',ice,16)
        label(sheet,20,1220,'Screen left then right   ·   Limit 1.35×',gold,16)
        label(marks,22,62+row*216,title,ice)
        for i,tier in enumerate(tiers):
            eyes,skin = boxes(shot,i)
            cx,cy = np.rint(np.array(eyes).reshape(-1,2).mean(0)).astype(int)
            label(sheet,20,556+i*193,tier,gold,16)
            for j,(im,key) in enumerate(zip(images,('s4b','s4c'))):
                tile = im.crop((cx-57,cy-42,cx+57,cy+77))
                y = 90+i*409
                x = 382+362*j
                label(sheet,x,y-31,f'{tier}  /  Stage 4{"bc"[j]}  /  3×',green if j else ice,17)
                sheet.paste(zoom(tile),(x,y))
                sheet.paste(tile,(20+j*175,584+i*193))
                values = records[shot][tier][key]
                label(sheet,20+j*175,715+i*193,'   '.join(f"{r['ratio']:.3f}" for r in values),green if j else ice,16)
            left,top = cx-37,cy-10
            marked = zoom(images[1].crop((left,top,left+74,top+36)),5)
            for group,col in [(eyes,'#ffee57'),(skin,'#65e4ff')]:
                for a,b,c,d in group:
                    ImageDraw.Draw(marked).rectangle(((a-left)*5,(b-top)*5,(c-left)*5-1,(d-top)*5-1),outline=col)
            marks.paste(marked,(12+i*380,87+row*216))
        sheet.save(dest/(shot+'.png'))
    marks.save(dest/'samples.png')

if __name__=='__main__':
    records = collect(sys.argv[1])
    maps()
    panels(sys.argv[1],records)
    for shot,group in records.items():
        for tier,values in group.items():
            for eye in values['s4c']:
                assert eye['ratio']<=1.35,(shot,tier,eye)
                assert eye['pupil']<min(eye['edges'])*.60,(shot,tier,eye)
