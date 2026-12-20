"""Paired native-pixel crops, candidate light checks and the head turn."""
from sheets import grid, P, Image
import contextlib, io, runpy, os, sys, json, numpy as np
review=P/'review'
out=review/'s5'
def capture(run,name):
    root=review if run.startswith(('before_','after_')) else review/'s5' if run.startswith('wax_') else out
    f=root/f'ingame/{run}/{name}.png'
    img=Image.open(f).convert('RGB')
    assert img.size==(1600,900)
    return img
def check(prefix):
    os.chdir(P)
    sys.argv=['luma.py','before']
    with contextlib.redirect_stdout(io.StringIO()) as table:
        lead=runpy.run_path(str(review/'inputs/luma.py'))
    assert table.getvalue().strip()==(review/'inputs/luma_before.txt').read_text().strip()
    rows={}
    def stats(pic,rect):
        if rect is None:return
        x=np.array(pic.crop(rect),float)
        m=x.mean((0,1))
        y=x@(.2126,.7152,.0722)
        delta=y[1:-1,1:-1]-(y[2:,1:-1]+y[:-2,1:-1]+y[1:-1,2:]+y[1:-1,:-2])/4
        return [y.mean(),np.ptp(m)/m.max(),100*abs(delta).mean()/y.mean()]
    for row,names in lead['NAMES'].items():
        old,new=[capture(f'{run}_{row}','01-close') for run in ('before',prefix)]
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
    (out/('measurements.json' if prefix in ('wax','lean') else prefix+'.json')).write_text(json.dumps(rows,indent=2))
    for name,row in rows.items():
        new=row['candidate']
        for k in ('vest','hair'):
            assert abs(new[k][0]/row['before'][k][0]-1)<=.1,(name,k)
        old_crown,new_crown=row['crown_luma']
        assert abs(new_crown/old_crown-1)<=.1,name
        assert 4<=new['vest'][2]<=6 and 150<=new['sleeve'][0]<=175,name
        assert 110<=new['cheek'][0]<=135 and .4<=new['cheek'][1]<=.46,name
        y,s,_=row['cheek_patch']
        assert 110<=y<=135 and .4<=s<=.46,name
    print('All nine pass the unrounded fixed-box checks and cheek and crown checks.')
def views(stage='s5',baseline='after',candidate='wax',label='Stage 5'):
    panels=[]
    for row in 'abc':
        shots=[capture(f'{prefix}_{row}','01-close') for prefix in (baseline,candidate)]
        for letter,x in zip('abc',[1260,800,340]):
            for title,pic in zip(('Installed',label),shots):
                panels.append((f'{row}{letter}   /   {title}',pic.crop((x-134,396,x+134,900))))
    grid(f'{stage}/looks',6,panels)
    close=capture(candidate+'_heads','01-close')
    grid(f'{stage}/heads',3,[(f'{name}   /   {label}',close.crop((x-124,385,x+124,645)))
                        for name,x in [('cc',150),('bb',800),('aa',1450)]])
    def turn(prefix,label,n):
        pic=capture(prefix+'_look',f'look_{n:02}')
        card=Image.new('RGB',(705,216))
        for j,x in enumerate((450,800,1150)):
            card.paste(pic.crop((x-117,475,x+118,691)),(235*j,0))
        return f'{label}   /   Turn {n}    ·    cc     bb     aa',card
    grid(f'{stage}/wax_before_after',1,[turn(baseline,'Installed',2),turn(candidate,label,2)])
    grid(f'{stage}/turn',2,[turn(candidate,label,n) for n in range(1,5)])

def pan():
    # A half-pixel pan in the game. Compare temporal curvature in the interior
    # of each surface, avoiding silhouette and HUD edges.
    boxes=[
        dict(skin=(787,270,813,285),sleeve=(728,355,749,395),hose=(765,452,792,505),vest=(765,410,789,440)),
        dict(skin=(795,381,805,387),sleeve=(772,415,778,430),hose=(786,450,796,472),vest=(787,434,796,444)),
        dict(skin=(799,422,803,425),sleeve=(789,436,791,441),hose=(795,452,798,459),vest=(795,444,799,448))]
    samples={}
    panels=[]
    for version in ('installed','candidate'):
        folder=P/f'work/s5/pan_{version}'
        result=samples[version]={}
        for level in range(4):
            pictures=[Image.open(f).convert('RGB') for f in sorted(folder.glob(f'*-lod{level}_*.png'))]
            assert len(pictures)==4
            panels.append((f'{version.title()}   /   LOD {level}',pictures[0].crop((687,214,913,665))))
            scores=result[level]={}
            for body,box in boxes[max(0,level-1)].items():
                frames=np.array([np.array(pic.crop(box),float) for pic in pictures])@(.2126,.7152,.0722)
                residual=abs(frames[1:-1]-(frames[2:]+frames[:-2])*.5)
                scores[body]=round(float(residual.mean()),3)
    (out/'pan.json').write_text(json.dumps(samples,indent=2))
    grid('s5/pan',4,panels)

if __name__=='__main__':
    prefix=(sys.argv[1:] or ['wax'])[0]
    if prefix=='wax':
        views()
        pan()
    check(prefix)
