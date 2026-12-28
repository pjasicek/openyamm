"""The blow beside the sprite's attack frames (side, three-quarter, front): attack_native.py -> $STOP/attack_native.png. One scale for all: the standing figure is equally high."""
from claude_boards import *
t,w=g.world('Attack'); H0=1.746; base=Image.open(C/'mm7_m470/native/m470sa0.png').convert('RGBA'); k0=base.crop(base.getbbox()).height
rows=[]
for view,az in ((2,-90),(1,-45)):
    for fr,i in (('ac',12),('ad',15),('ae',19),('af',25),('ag',29),('ah',34)):
        s=Image.open(C/f'mm7_m470/native/m470{fr}{view}.png').convert('RGBA'); s=s.crop(s.getbbox()); k=H0/k0*420/2.4; s=s.resize((round(s.width*k),round(s.height*k)),Image.Resampling.NEAREST)
        card=Image.new('RGB',(420,420),(89,95,103)); card.paste(s,(210-s.width//2,395-s.height),s); rows.append((card,f'sprite {fr}{view}'))
        rows.append((draw(skin(w,i),az,3,(0,1.06,.35),2.4,420),f'model f{i} {t[i]:.2f} s {az}'))
board('attack_native',rows,6)
