"""gameboard.py: review/claude/stopE/game_board.jpg: day and dungeon, front, quarter and behind, model left, original sprite right, unscaled game pixels"""
import glob
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20);R=[('day','front',(290,330,1330,880)),('day','quarter',(190,320,1230,870)),('day','behind',(290,330,1330,880)),('dungeon','front',(290,290,1330,840)),('dungeon','behind',(290,290,1330,840))]
W=Image.new('RGB',(2090,len(R)*560))
for i,(r,v,b) in enumerate(R):
    for j,k in enumerate(('model','sprite')):a=Image.open(glob.glob(str(P/f'review/claude/stopE/game/{r}/*-{v}_{k}.png'))[0]).convert('RGB').crop(b);W.paste(a,(j*1050,i*560));ImageDraw.Draw(W).text((j*1050+8,i*560+4),f'{r}, {v}: '+('new model' if j==0 else 'original sprite'),(255,240,120),font=F)
W.save(P/'review/claude/stopE/game_board.jpg',quality=92)
