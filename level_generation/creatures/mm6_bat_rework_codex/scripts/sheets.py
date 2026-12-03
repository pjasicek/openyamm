from common import *
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def sheet(rows,path,w,h,cols,title):
    im=Image.new('RGB',(cols*w,46+((len(rows)+cols-1)//cols)*(h+28)),(32,34,36));d=ImageDraw.Draw(im);d.text((12,12),title,font=font,fill='white')
    for i,(label,f) in enumerate(rows):
        if not f.exists():continue
        tile=Image.open(f).convert('RGB');tile.thumbnail((w-4,h),Image.Resampling.LANCZOS)
        x=(i%cols)*w;y=46+(i//cols)*(h+28)
        im.paste(tile,(x+(w-tile.width)//2,y+(h-tile.height)//2));d.text((x+5,y+h+2),label,font=font,fill='white')
    im.save(path,quality=91)
def main():
    shots=P/'review/shots'
    for label,patterns in [('roles',['standing_three-quarter','attack_melee_three-quarter','hit_three-quarter','dead_three-quarter']),('details',['attack_melee_head','standing_wing-claw','standing_underside','walking_side','standing_opposite-side'])]:
        rows=[]
        for tier in 'abc':
            for pattern in patterns:
                f=next(shots.glob(f'bat_{tier}_{pattern}*.png'));rows.append((f'{tier.upper()} · {pattern.replace("_"," ")}',f))
        sheet(rows,P/f'review/{label}.jpg',450,176,3 if label=='details' else 2,'Approved MM6 body on the left · LoMM motion candidate on the right')
    game=P/'review/game'
    for place in ['indoor','low','outdoor']:
        rows=[]
        for tier in (481,482,483):
            for role in ['Fly','Attack','Hit','Dead']:
                for version in ['before','after']:
                    f=game/f'{place}_{version}/{tier}-{role}.png';rows.append((f'{tier} · {role} · {version}',f))
        if all(f.is_file() for _,f in rows):sheet(rows,game/f'{place}.jpg',380,213,4,place+' · paired engine captures, identical view and settings')
if __name__=='__main__':main()
