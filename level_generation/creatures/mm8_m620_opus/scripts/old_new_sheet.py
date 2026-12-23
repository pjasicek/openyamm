"""review/installed_old_new.png: the old installed model on the left, the new one on the right, same places and light (review/ingame/old_* and inst_*, HUD off)."""
from PIL import Image, ImageDraw; import glob
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/review/'
ROWS=[('front, three tiers','near','all','all',(180,260,1420,900)),('back','near','back','back',(180,260,1420,900)),('head','near','head_a','head_a',(540,380,1060,900)),
      ('attack (the old one had none, it walked)','attack','clip_08','clip_17',(280,250,1500,880)),('dead','dead','clip_10','clip_10',(0,420,1240,900)),('Xeen, Nathan in his cell','placed','nathan_front','nathan_front',(380,60,1220,900)),('Xeen, Sky','placed','sky_front','sky_front',(380,60,1220,900))]
g=lambda r,m,n,b: Image.open(glob.glob(f'{P}ingame/{r}_{m}/*{n}.png')[0]).convert('RGB').crop(b)
W=1000; H=[W*(b[3]-b[1])//(b[2]-b[0]) for *_,b in ROWS]; S=Image.new('RGB',(2*W+10,sum(H)+10*len(H))); d=ImageDraw.Draw(S); y=0
for (t,m,a,b,box),h in zip(ROWS,H):
    for k,(r,n) in enumerate((('old',a),('inst',b))): S.paste(g(r,m,n,box).resize((W,h),3),(k*(W+10),y)); d.text((k*(W+10)+10,y+8),('OLD: ' if k==0 else 'NEW: ')+t,fill='white',font_size=28,stroke_width=2,stroke_fill='black')
    y+=h+10
S.save(P+'installed_old_new.png'); print(S.size)
