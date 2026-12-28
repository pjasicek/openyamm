"""One-to-one crops from the private Emerald Island tours."""
from pathlib import Path
import re,sys
from palettes import looks,swatches,bitmap,base
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
src=p/'work/film'
dst=p/'review/stop_b'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def plate(name,n,items):
    for i,(path,label,box) in enumerate(items):
        with Image.open(src/(path+'.png')) as raw:
            assert raw.size==(1280,720)
            cell=raw.crop(box)
        if i==0:
            w,h=cell.width,cell.height+30
            assert len(items)%n==0
            panel=Image.new('RGB',(n*(w+2)-2,(h+2)*(len(items)//n)-2),(19,23,29))
            draw=ImageDraw.Draw(panel)
        assert cell.size==(w,h-30)
        x,y=i%n*(w+2),i//n*(h+2)
        draw.text((x+10,y+5),label,font=font,fill=(229,226,209))
        panel.paste(cell,(x,y+30))
    panel.save(dst/f'game_{name}.jpg',quality=97,subsampling=0)
def strike():
    items=[]
    report=[]
    for run,mid,label in [('ai',322,'MM7'),('baa',14173,'Rise of Baa')]:
        root=src/run
        assert ('standard:rise_of_baa' in (root/'prepare.yml').read_text())==(run=='baa')
        trace=[line for line in (root/'ai_trace.log').read_text().splitlines() if f'monster={mid} ' in line]
        assert any('decision=pursue target=party' in line for line in trace)
        start,=[line for line in trace if 'decision=attack_melee target=party' in line]
        impact,=[line for line in trace if 'event=impact' in line]
        assert any('main=Attack' in line for line in trace[trace.index(start):trace.index(impact)])
        elapsed=float(impact.split()[1][2:])-float(start.split()[1][2:])
        assert .667 <= elapsed <= .667+1/128
        hit,=[line for line in (root/'combat_trace.log').read_text().splitlines()
              if 'monster_attack_result' in line and f'actor_monster_id={mid} ' in line]
        assert 'event_type=monster_melee_impact' in hit and 'applied=true' in hit, f'{run} missed, repeat that tour'
        damage=int(re.search(r'final_damage=(\d+)',hit)[1])
        assert damage>0 and f'member_health={45-damage} ' in hit
        blocks=(root/'game.log').read_text().split('Menu tour console: > arena dump 8')
        assert len(blocks)==12
        first=next(i for i,block in enumerate(blocks) if impact in block)
        report.extend([f'{label} {mid}',*trace,hit,f'{elapsed:.3f} s to impact, first observed in shot {first:02d}'])
        for i,block in enumerate(blocks[1:],1):
            hp=int(re.search(r'Menu tour console: Ann HP (\d+)/45',block)[1])
            assert f'> screenshot strike_{i:02d}' in block
            assert hp==(45 if i<first else 45-damage)
            report.append(f'strike_{i:02d}   Ann HP {hp}/45')
            if i in (2,4,6,first-1,first,11):
                title=f'{label} {mid}   /   {i:02d}   /   Ann {hp} HP'
                if i==first:title+=f'   (−{damage})'
                items.append((f'{run}/strike_{i:02d}',title,(426,86,826,690)))
        report.append('')
    plate('strike',6,items)
    (dst/'strike.txt').write_text('\n'.join(report))

if 'rows' not in sys.argv:strike()
if 'strike' in sys.argv:sys.exit()
plate('pair',2,[(f'{run}/{i:02d}-{run}_{kind}',label+'    /    '+ ('322      mm7_m406      326' if i==1 else '322'),box)
                for i,kind,box in [(1,'group',(230,80,1050,580)),(2,'face',(230,220,1050,720))]
                for run,label in [('old','Current'),('new','Candidate')]])
box=(206,174,1074,585)
for k in range(4):
    plate(f'L{k}',1,[(f'line/{1+3*k+i:02d}-line_L{k}_{i}',f'LOD {k}     /     {322+i*3}  ·  {323+i*3}  ·  {324+i*3}',box) for i in range(3)])
plate('backs',1,[(f'backs/{k-1:02d}-backs_L{k}_1',f'LOD {k}      /      325  ·  326  ·  327',box) for k in (2,3)])
def row_comparison():
    panel=Image.new('RGB',(912,40+9*338),(22,26,32))
    draw=ImageDraw.Draw(panel)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    for x,label in [(16,'MM7'),(227,'Native'),(463,'Installed'),(696,'Candidate')]:
        draw.text((x,10),label,font=font,fill='#dcd9d0')
    for i,(skin,pid) in enumerate(zip(looks,swatches)):
        mid=322+i
        y=40+i*338
        draw.text((16,y+104),str(mid),font=title,fill='#ffd997')
        draw.multiline_text((16,y+142),f'{skin}\n{base[mid][1][:-1]}\nACT {pid}',font=font,fill='#dcd9d0',spacing=8)
        native=bitmap(pid)
        native=native.crop(native.getbbox())
        native=native.resize((round(294*native.width/native.height),294),Image.Resampling.NEAREST)
        draw.rectangle((144,y,398,y+333),fill='#646567')
        panel.paste(native,(271-native.width//2,y+20),native)
        row,col=divmod(i,3)
        x=[383,640,899][col]
        for j,tour in enumerate(['oldline','line']):
            with Image.open(src/tour/f'0{row+1}-{tour}_L0_{row}.png') as image:
                assert image.size==(1280,720)
                panel.paste(image.crop((x-126,213,x+126,547)),(404+256*j,y))
    panel.save(dst/'game_rows.jpg',quality=96,subsampling=0)
row_comparison()
if 'rows' in sys.argv:sys.exit()
plate('fight',4,[(f'{tour}/{clip}_{i:02d}',f'{clip}    /    {i}',(399,0,881,561) if clip=='Death' and i==2 else (399,84,881,645))
                 for tour,clip,frames in [('fight','Walking',[1,2,3,4]),('fight','Attack',[2,4,5,7]),('fight','Hit',[1,2,3,4]),
                                           ('fall','Death',[2,3,5]),('fall','Corpse',[1])] for i in frames])
plate('melee',4,[(f'melee/melee_{i:02d}',f'Attack    /    {i}',(342,112,855,720)) for i in range(1,9)])
