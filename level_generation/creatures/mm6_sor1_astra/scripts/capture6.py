"""Unretouched tour crops and fixed panel samples in the close shot."""
from review6 import *
import csv
folder=P/'review/ingame'
def shot(run,name):
    return Image.open(folder/run/(name+'.png')).convert('RGB')
def crops():
    cells=[]
    for run,title in [('after2','Before'),('after3','Under-robe')]:
        im=shot(run,'01-close')
        for label,c in [('Warlock',315),('Magician',800),('Sorcerer',1280)]:
            region=im.crop((c-110,531,c+110,900))
            cells.append((title+'   /   '+label,region.resize((440,738),Image.Resampling.NEAREST)))
    page.board('game_close','NEW SORPIGAL    /    Standing at party height    ·    2× pixels',cells,3)
    cells=[]
    for run,title in [('after2','Before'),('after3','Under-robe')]:
        im=shot(run,'02-near')
        cells.append((title+'    /    633    ·    632    ·    631',im.crop((419,340,1181,678)).resize(
            (1143,507),Image.Resampling.NEAREST)))
    page.board('game_near','NEAR    /    All three hems clear of the HUD',cells,1)
    cells=[]
    for k in range(1,5):
        im=shot('after3_look',f'look_{k:02}')
        cells.append((f'Look   /   {k}',im.crop((220,390,1370,900))))
    page.board('game_look','LOOK    /    Turned bodies, live idle',cells,1)
    cells=[]
    for phase,num,x,y in [('death',1,789,374),('death',2,789,374),('death',3,789,384),
                          ('approach',1,227,234),('approach',1,724,234),('approach',1,1082,234),
                          ('approach',3,470,250),('approach',7,194,225),('approach',12,710,246),
                          ('fight',1,977,220),('fight',3,1152,225),('fight',4,1288,240)]:
        im=shot('after3_fight',f'{phase}_{num:02}')
        cells.append((f'{phase.capitalize()}   /   {num:02}',im.crop((x-184,y-178,x+184,y+178))))
    page.board('game_fight','LIVE    /    Fall, approach and spells at native resolution',cells,3)
def samples():
    # Keep the gold rails out of the samples. In the middle column the HUD covers the lower half.
    boxes={'A':[(1278,625),(1280,665),(1282,705),(1283,745),(1284,785),(1286,825),(1288,865)],
           'B':[(800,625),(800,665),(800,690)],
           'C':[(322,625),(321,665),(319,705),(318,745),(317,785),(315,825),(313,865)]}
    im=np.asarray(shot('after3','01-close'),float)
    with (dest/'close.csv').open('w') as stream:
        writer=csv.writer(stream)
        writer.writerow(['tier','left','top','width','height','red','green','blue','mean_Y','median_Y','min_Y','max_Y'])
        for key,points in boxes.items():
            vals=[]
            for x,y in points:
                width=1 if y==625 else 2 if y<700 else 4 if y<760 else 6
                start=x-(width-1)//2
                a=im[y-8:y+8,start:start+width]
                v=(a@LUMA).flatten()
                vals.extend(v)
                writer.writerow([key,start,y-8,width,16,*a.mean((0,1)).round(2),*np.round([v.mean(),np.median(v),v.min(),v.max()],2)])
            print(key,'pixels',len(vals),'mean',np.mean(vals).round(2),'range',np.percentile(vals,[0,100]).round(2))
if __name__=='__main__':
    samples()
    if 'measure' not in sys.argv:crops()
