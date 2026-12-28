from PIL import Image,ImageDraw
import glob
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/'; G=P+'review/claude/stopB/game/'; O=P+'review/claude/stopB/'
def strip(rows,box,sc,out):
    w,h=int((box[2]-box[0])*sc),int((box[3]-box[1])*sc); o=Image.new('RGB',(w,h*len(rows)))
    for i,(f,t) in enumerate(rows): a=Image.open(G+f).convert('RGB').crop(box).resize((w,h),3); ImageDraw.Draw(a).text((8,6),t,fill='white'); o.paste(a,(0,i*h))
    o.save(O+out)
strip([('origday/02-near.png','original sprites'),('astraday/02-near.png','Astra'),('day/02-near.png','now')],(400,340,1200,680),2,'game_day_near.png')
strip([('origtomb/01-close.png','original sprites'),('tomb/01-close.png','now')],(0,300,1600,900),1,'game_tomb.png')
strip([('origday/03-mid.png','original sprites'),('astraday/03-mid.png','Astra'),('day/03-mid.png','now')],(680,390,920,530),6,'game_day_far.png')
o=Image.new('RGB',(1800,1800))
for r,d in enumerate(('origfaces','astrafaces','faces')):
    for i,f in enumerate(sorted(glob.glob(G+d+'/*.png'))[:3]): a=Image.open(f).convert('RGB').crop((640,380,960,700)).resize((600,600),3); ImageDraw.Draw(a).text((6,4),d,fill='white'); o.paste(a,(i*600,r*600))
o.save(O+'game_faces.png')
