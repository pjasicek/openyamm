import yaml,re,os,glob
from PIL import Image, ImageDraw
OUT='level_generation/creatures/xeen_model_audit_20261130/sheets'
SP='reference/mm4_5_world_of_xeen/unpacked/sprites'
d=yaml.safe_load(open('assets_dev/worlds/xeen/source/monsters.yml'))['families']
src={}
for l in open('devdocs/xeen/research/XEEN_SYSTEMS.md'):
    m=re.match(r'\| [A-Z]{3} \| ([XD]\d+) \| ([^|]+?)\*? \|',l)
    if m: src[m.group(2).strip().rstrip('*').lower()]=m.group(1)
names={}
for l in open('assets_dev/worlds/xeen/data_tables/monster_data.txt',encoding='latin1'):
    f=l.split('\t')
    if f[0].isdigit(): names[int(f[0])]=f[1]
# XEEN_SYSTEMS.md's code is the monster's index; the picture it draws can differ (D62 Witch draws image 63).
import json
IMG={(w, e['index']): e['image'] for w, rows in
     json.load(open('level_generation/creatures/xeen_tiers_claude/xeen_monster_images.json')).items() for e in rows}
def orig(code):
    w='xeen' if code[0]=='X' else 'dark'; img=IMG.get((w,int(code[1:])),int(code[1:]))
    p=f"{SP}/{w}/{img:03d}.mon/frame_0000.png"
    return p if os.path.exists(p) else None
C=150; H=210; LBL=16
fams=list(d.items()); per=7
for s in range(0,len(fams),per):
    chunk=fams[s:s+per]
    W=Image.new('RGB',(C*11,(H+LBL*2)*len(chunk)),(35,35,35)); dr=ImageDraw.Draw(W)
    for r,(k,f) in enumerate(chunk):
        y=r*(H+LBL*2)
        dr.text((4,y+2),f"{k}  ({f.get('model','').split('/')[-1]})",fill=(255,255,0))
        codes=[]
        for t,v in f.get('tiers',{}).items():
            c=src.get(v['name'].lower()); 
            if c and c not in [x[0] for x in codes]: codes.append((c,v['name']))
        for b in f.get('bosses',[]) or []:
            c=src.get(b['name'].lower())
            if c and c not in [x[0] for x in codes]: codes.append((c,b['name']))
        x=0
        for c,n in codes[:4]:
            p=orig(c)
            if p:
                im=Image.open(p).convert('RGBA'); sc=min(C/im.width,H/im.height,3); im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.NEAREST)
                W.paste(im,(x+(C-im.width)//2,y+LBL+(H-im.height)),im)
            dr.text((x+2,y+LBL+H+1),f"{n} {c}"+('' if p else ' (none)'),fill=(150,220,255))
            x+=C
        x=4*C; dr.line([(x-2,y),(x-2,y+H+2*LBL)],fill=(200,200,200),width=2)
        caps=[i for i in range(f['block'],f['block']+10) if os.path.exists(f'output/xeen_site_monsters/{i}.png')]
        if k=='sprites': caps=[i for i in caps if i<11534]
        if k=='dark_sprites': caps=[i for i in caps if i>=11534]
        for i in caps[:7]:
            im=Image.open(f'output/xeen_site_monsters/{i}.png').convert('RGB'); w,h=im.size; im=im.crop((int(w*.31),int(h*.08),int(w*.69),h)); im.thumbnail((C,H))
            W.paste(im,(x,y+LBL)); dr.text((x+2,y+LBL+H+1),names.get(i,str(i))[:22],fill=(200,255,200)); x+=C
    W.save(f"{OUT}/sheet_{s//per:02d}.jpg",quality=85)
print('ok')
