import sys,numpy as np; from PIL import Image
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/'; rows=[]
for s in sys.argv[2:]:
    r=[]
    for v in ('front','left','back','right'):
        a=Image.open(P+f'work/claude/repaint/{s}_{v}.png').convert('RGB'); b=Image.open(P+f'references_repaint_claude/{s}_{v}.png').convert('RGB').resize(a.size,Image.LANCZOS); a=np.array(a,float); b=np.array(b,float)
        ma=abs(a-a[2,2]).max(2)>14; mb=abs(b-np.median(b[:40,:40].reshape(-1,3),0)).max(2)>32; o=np.zeros(ma.shape+(3,),'u1'); o[ma&mb]=(90,90,90); o[ma&~mb]=(255,60,60); o[~ma&mb]=(60,160,255); print(s,v,'IoU %.4f'%((ma&mb).sum()/(ma|mb).sum()),'missing %.4f extra %.4f'%((ma&~mb).sum()/ma.sum(),(~ma&mb).sum()/ma.sum())); r.append(np.array(Image.fromarray(o).resize((480,480),Image.LANCZOS)))
    rows.append(np.concatenate(r,1))
Image.fromarray(np.concatenate(rows)).save(sys.argv[1])
