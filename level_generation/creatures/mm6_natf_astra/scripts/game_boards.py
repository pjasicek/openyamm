"""Boards of the game pictures in work/film (game.py): game_boards.py -> review/claude/stop_b2/13 to 17. The original sprite, the candidate and the installed model stand on one spot in one light."""
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]; F=P/'work/film'; O=P/'review/claude/stop_b2'
def pic(kind,key,box,h):
    f=sorted(F.glob(f'[0-9][0-9]-{kind}_{key}.png'))
    if not f: print('missing',kind,key); return Image.new('RGB',(h,h),(60,0,0))
    i=Image.open(f[-1]).convert('RGB'); w_,h_=i.size; i=i.crop([round(b*s) for b,s in zip(box,(w_,h_,w_,h_))]); return i.resize((round(i.width*h/i.height),h),Image.LANCZOS)
def board(rows,f,bar=22):
    W=max(sum(i.width+4 for i,_ in r) for r in rows); H=sum(r[0][0].height+bar for r in rows); o=Image.new('RGB',(W,H),(24,26,30)); d=ImageDraw.Draw(o); y=0
    for r in rows:
        x=0
        for i,t in r: o.paste(i,(x,y)); d.text((x+6,y+i.height+5),t,fill=(255,220,120)); x+=i.width+4
        y+=r[0][0].height+bar
    o.save(O/f); print(f,o.size)
KIND=(('sprite','original sprite'),('looks','candidate'),('live','installed today'))
one=(.32,.02,.68,.98)
if __name__=='__main__':
    for n,light in ((13,'day'),(14,'dark')):
        name={'day':'day','dark':'dungeon'}[light]
        board([[(pic(f'{k}_{light}','row',(.08,.12,.92,.88),560),f'{t}, {name}: looks 604, 605, 606'+(', from three sides' if light=='day' else ''))] for k,t in KIND],f'{n}_game_{name}_row.png')
        board([[(pic(f'{k}_{light}',a,one,640),f'{t} {a}, {name}') for a in (['604','605','606']+(['quarter','side','back','natm','face'] if light=='day' else []))] for k,t in KIND],f'{n}b_game_{name}_close.png')
    M=('raise_arm','slash','cast','hit','fall','corpse','walk','run')
    board([[(pic(l,m,(.2,.02,.8,.98),520),f'{m}, {"day" if l=="day" else "dungeon"}') for m in M] for l in ('day','dark')],'15_game_moments.png')
