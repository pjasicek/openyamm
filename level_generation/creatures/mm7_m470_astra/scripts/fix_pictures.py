"""Small before/after pictures of the fix log that claude_boards.py does not make: limb thickness beside the sprite, wind-up and blow of the attack."""
from claude_boards import *
from PIL import ImageDraw
F_=P/'review/claude/fixes'; old,new=mesh(P/'work/detail_surface.npz'),mesh(W/'detail_surface.npz')
def native(i,h=680):
    src=Image.open(C/f'mm7_m470/native/m470sa{i}.png').convert('RGBA'); src=src.crop(src.getbbox()); src=src.resize((round(h*src.width/src.height),h),Image.Resampling.NEAREST)
    card=Image.new('RGB',(374,720),bg); card.paste(src,((374-src.width)//2,20),src); return card
for n,q in (('before',old),('after',new)):
    h=q[0][:,2].max(); im=Image.new('RGB',(374*4,720))
    for c,(i,a) in enumerate(((0,0),(1,-45))):
        im.paste(native(i),(748*c,0)); im.paste(shot(q,(a,0,(0,0,h/2),h*720/680),720).crop((173,0,547,720)),(748*c+374,0))
    im.save(F_/f'limbs_{n}.jpg',quality=86)
import motion, claw_audition as ca
for n,name in (('before',''),('after','lich')):
    R,pos,t=motion.make('Attack',name); im=Image.new('RGB',(1440,720)); d=ImageDraw.Draw(im)
    for c,i in enumerate((11,14,17,19)):
        x=ca.pose_all(R,pos,i); im.paste(ca.pic(x,0,0,(0,1.2,.3),1.9,360,2.15),(360*c,0)); im.paste(ca.pic(x,-90,2,(0,1.0,.35),2.3,360),(360*c,360)); d.text((360*c+6,4),f'{n} f{i}'+(' hit' if i==19 else ''),'white')
    im.save(F_/f'attack_{n}.jpg',quality=86)
