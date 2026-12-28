"""closeboard.py: review/claude/stopB/close_ups.jpg, crops of game pictures of the final file"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]/'review/claude/stopB';F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18);W=Image.new('RGB',(2100,1580))
for n,p,b,at,s in (('C, his right side','day_close/02-left',(120,0,690,780),(0,0),(570,780)),('A, his left side','day_close/04-right',(930,0,1440,780),(580,0),(510,780)),('behind','day_close/03-back',(230,0,970,700),(1100,0),(825,780)),('attack in the game','day_fight/fight_05',(440,390,1180,830),(0,790),(1312,780)),('corpse on flat ground, 2x','day_fight/death_08',(560,550,940,770),(1322,790),(778,450))):
    W.paste(Image.open(D/f'game/{p}.png').convert('RGB').crop(b).resize(s,Image.LANCZOS),at);ImageDraw.Draw(W).text((at[0]+6,at[1]+4),n,(255,240,120),font=F)
W.save(D/'close_ups.jpg',quality=92)
