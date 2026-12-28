"""Before (STOP B, work/stop_b_keep/ready) and after (ready/ or the given folder) for each point of the review of STOP B, textured, same camera and light: fix_pics_b2.py [work/lod] [Q01 ...] -> review/claude/fixes/Q??_{before,after}.jpg and stop_b2/00_before_after.png"""
import sys
from other import *
from PIL import ImageDraw
now=next((a for a in sys.argv[1:] if '/' in a or a=='ready'),'ready'); only=[a for a in sys.argv[1:] if a[0]=='Q']; O=P/'review/claude/fixes'; O2=P/'review/claude/stop_b2'
def at_(m,at,i=0): return tuple(m.s.point(at[0],i)+np.array(at[1])) if isinstance(at[0],str) else at
# name: clip, frame, [(az, el, at, size)], perspective distance
E={'Q01_feathers':('Standing',0,[(-70,8,('B_R_UpperArm',(0,0,-.03)),.42),(-150,8,('B_R_UpperArm',(0,0,-.05)),.42),(-20,5,('B_R_Forearm',(-.03,0,-.10)),.34),(150,5,('B_R_Forearm',(-.03,0,-.10)),.34)]),
 'Q02_hip_pelt':('Standing',0,[(0,0,(0,-.12,.88),.40),(180,0,(0,.1,.88),.40),(-60,0,(-.1,0,.88),.40),(0,0,(0,-.12,.86),.22)]),
 'Q03_hair':('Standing',0,[(0,0,(0,-.02,1.57),.40),(-35,0,(0,-.02,1.57),.40),(90,0,(0,-.02,1.57),.40),(180,0,(0,-.02,1.57),.40)]),
 'Q04_blade':('Standing',0,[(0,0,('B_R_Hand',(-.03,0,.06)),.42),(-60,5,('B_R_Hand',(-.03,0,.06)),.42),(180,0,('B_R_Hand',(-.03,0,.06)),.42),(-90,0,('B_R_Hand',(0,-.08,-.10)),.95)]),
 'Q05_side_cloth':('Standing',0,[(0,0,(.06,0,.78),.55),(30,0,(.08,0,.78),.55),(-30,0,(.06,0,.78),.55),(130,0,(.08,0,.78),.55)]),
 'Q06_eyes_collar_grip':('Standing',0,[(0,0,(0,-.1,1.56),.20),(0,8,(0,-.08,1.37),.30),(-30,8,('B_L_Hand',(0,0,0)),.30),(-60,40,('B_L_Hand',(0,0,0)),.30)])}
M={'before':natf('work/stop_b_keep/ready'),'after':natf(now)}; rows=[]
for n,(clip,i,cams) in E.items():
    if only and not any(n.startswith(q) for q in only): continue
    for w,m in M.items():
        m.load(clip); I=[m.render(i,a,e,at_(m,at,i),z,620,1,2,1. if z<.6 else 2.,1) for a,e,at,z in cams]; o=Image.new('RGB',(620*len(I),644),(24,26,30)); d=ImageDraw.Draw(o)
        for k,q in enumerate(I): o.paste(q,(620*k,0)); d.text((620*k+6,627),f'{n} {w}, {cams[k][0]} deg',fill=(255,220,120))
        o.save(O/f'{n}_{w}.jpg',quality=90); rows.append(o)
    print(n,flush=True)
if not only:
    o=Image.new('RGB',(rows[0].width,644*len(rows))); [o.paste(q,(0,644*k)) for k,q in enumerate(rows)]; o.save(O2/'00_before_after.png')
