"""Paired native-pixel crops, candidate light checks and the MM7 combat tour."""
from sheets import grid, P, Image
import runpy, os, sys, json, numpy as np
review=P/'review'
out=review/'s4'
def capture(run,name):
    f=review/f'ingame/{run}/{name}.png'
    img=Image.open(f).convert('RGB')
    assert img.size==(1600,900)
    return img
def check():
    os.chdir(P)
    sys.argv=['luma.py','candidate']
    lead=runpy.run_path(str(review/'inputs/luma.py'))
    rows={}
    def stats(pic,rect):
        if rect is None:return
        x=np.array(pic.crop(rect),float)
        m=x.mean((0,1))
        y=x@(.2126,.7152,.0722)
        delta=y[1:-1,1:-1]-(y[2:,1:-1]+y[:-2,1:-1]+y[1:-1,2:]+y[1:-1,:-2])/4
        return [y.mean(),np.ptp(m)/m.max(),100*abs(delta).mean()/y.mean()]
    for row,names in lead['NAMES'].items():
        old,new=[capture(f'{prefix}_{row}','01-close') for prefix in ('before','candidate')]
        for j,name in enumerate(names):
            oldrow,current=[{key:stats(pic,boxes[j]) for key,boxes in lead['BOX'].items()} for pic in (old,new)]
            # The stock boxes on the left cross the eye and neck. Record a
            # second, explicitly separate check on cheek and crown for all three.
            x=[333,810,1264][j]
            crown=[338,800,1262][j]
            skin=stats(new,(x-4,464,x+4,473))
            # Match the distance below the crown on each silhouette. Omit
            # the crosshair over the middle head from both patches.
            hair=[]
            for pic,top in [(old,431),(new,425)]:
                patch=np.asarray(pic.crop((crown-17,top+6,crown+17,top+15)))
                if j==1:patch=patch[:,abs(np.arange(34)-17)>6]
                hair.append(float((patch@(.2126,.7152,.0722)).mean()))
            rows[name]=dict(before=oldrow,candidate=current,cheek_patch=skin,crown_luma=hair)
    (out/'measurements.json').write_text(json.dumps(rows,indent=2))
    for name,row in rows.items():
        new=row['candidate']
        for k in ('vest','hair'):
            assert abs(new[k][0]/row['before'][k][0]-1)<=.1,(name,k)
        old_crown,new_crown=row['crown_luma']
        assert abs(new_crown/old_crown-1)<=.1,name
        assert 4<=new['vest'][2]<=6 and 150<=new['sleeve'][0]<=175,name
        assert 110<=new['cheek'][0]<=135 and .4<=new['cheek'][1]<=.46,name
    print('All nine pass the unrounded fixed-box checks.')
def views():
    for shot,centres,top,half,bottom in [('01-close',[340,800,1260],396,134,900),
                                        ('02-near',[547,800,1053],363,94,676)]:
        panels=[]
        for row in 'abc':
            pics=[capture(f'{prefix}_{row}',shot) for prefix in ('before','candidate')]
            for j,letter in enumerate('abc'):
                x=centres[2-j]
                for label,pic in zip(('before','Astra'),pics):
                    panels.append((f'{row}{letter}   /   {label}',pic.crop((x-half,top,x+half,bottom))))
        grid('s4/'+shot,6,panels)
    panels=[]
    for row in 'abc':
        for prefix,label in [('before','before'),('candidate','Astra')]:
            crop=capture(f'{prefix}_{row}','03-mid').crop((680,385,920,525))
            panels.append((f'{row}c     {row}b     {row}a      /      {label}    ·    2×',crop.resize((480,280),0)))
    grid('s4/03-mid',2,panels)
    panels=[]
    for prefix,label in [('before','Before'),('candidate','Astra')]:
        for i in [1,4]:
            pic=capture(prefix+'_look',f'look_{i:02}')
            card=Image.new('RGB',(705,205))
            for j,x in enumerate((450,800,1150)):
                card.paste(pic.crop((x-117,475,x+118,680)),(235*j,0))
            panels.append((f'{label}   /   Look {i}    ·    cc     bb     aa',card))
    grid('s4/look',2,panels)
def fight():
    panels=[]
    for shot,n,box in [('hit',1,(875,245,1325,625)),('hit',2,(875,435,1325,815)),
                       ('fall',1,(875,460,1325,840)),('fall',2,(875,486,1325,866)),
                       ('death',1,(560,327,1010,707)),('death',2,(469,460,919,840))]:
        run='hit' if shot in ('hit','fall') else 'fight'
        panels.append((f'{shot.title()}   /   {n:02}',capture(f'candidate_{run}',f'{shot}_{n:02}').crop(box)))
    grid('s4/hit',3,panels)
    panels=[]
    for shot,n in [('approach',1),('approach',6),('fight',2)]:
        for code,label in [('before','Before'),('candidate','Astra')]:
            img=capture(code+'_fight',f'{shot}_{n:02}')
            panels.append((f'{label}   /   {shot} {n:02}',img.crop((411,213,1189,538))))
    grid('s4/fight',2,panels)
if __name__=='__main__':
    check()
    views()
    fight()
