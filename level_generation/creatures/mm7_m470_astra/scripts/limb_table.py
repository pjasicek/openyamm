"""Widths against the sprite in thousandths of the figure height, front view, both figures equally high: across the limb at the same places of sprite and model (the outlines now cover each other, so one set of places serves both).
limb_table.py -> $STOP/limb_table.tsv and .png (the lines that were measured)."""
from claude_boards import *
t,w=g.world('Standing'); x=skin(w,0); h=float(x[:,1].max()-x[:,1].min()); S_=1360; K=S_/1000
src=Image.open(C/'mm7_m470/native/m470sa0.png').convert('RGBA'); src=src.crop(src.getbbox()); src=src.resize((round(S_*src.width/src.height),S_),Image.Resampling.NEAREST)
a=Image.new('RGBA',(800,1440),(0,0,0,0)); al=A(src)[:,:,3]>0; mid=np.mean([np.flatnonzero(al[y]).mean() for y in range(12,50)]); a.paste(src,(round(400-mid),40)); am=A(a)[:,:,3]>0; ap=Image.new('RGB',a.size,(89,95,103)); ap.paste(a,(0,0),a)
im=draw(x,0,0,(0,h/2,0),h*1440/S_,1440).crop((320,0,1120,1440)); q=A(im).astype(int); bm=abs(q-q[2,2]).sum(2)>6
def across(mask,p,d):
    n=A([-d[1],d[0]])/np.hypot(*d); p=A(p,float); inside=lambda t: mask[int(round(p[1]+n[1]*t)),int(round(p[0]+n[0]*t))]
    lo=hi=0.
    if not inside(0): return None
    while inside(lo-.5): lo-=.5
    while inside(hi+.5): hi+=.5
    return p+n*lo,p+n*hi,(hi-lo+.5)/K
def at(u,v): return (400+u*K,40+v*K)        # thousandths from the middle and from the crown
PLACES=dict(skull_at_eyes=((0,100),(0,1)),skull_upper_teeth=((0,133),(0,1)),jaw_150=((0,150),(0,1)),upper_arm_mid=((-150,246),(-62,78)),above_elbow=((-166,268),(-55,85)),cuff_elbow=((-190,330),(-10,60)),cuff_wrist=((-200,412),(-8,60)),waist=((0,340),(0,1)),hips=((0,455),(0,1)),thigh=((-68,600),(-10,100)),knee=((-85,740),(-10,100)),calf=((-95,800),(-10,100)),ankle=((-110,925),(-10,100)))
rows=[]; da,db=ImageDraw.Draw(ap),ImageDraw.Draw(im)
for k,(p,d) in PLACES.items():
    r=[]
    for m,dr in ((am,da),(bm,db)):
        z=across(m,at(*p),d)
        if z is None: r.append(float('nan')); continue
        dr.line((*z[0],*z[1]),fill=(80,255,120),width=3); r.append(z[2])
    rows.append((k,*r))
def crotch(m):
    for v in range(int(40+480*K),int(40+640*K)):
        if not m[v,380:421].all(): return (v-40)/K
def shoulder(m,u): return (np.flatnonzero(m[:,int(400+u*K)])[0]-40)/K
rows+=[('crotch_below_crown',crotch(am),crotch(bm))]+[(f'shoulder_line_at_{abs(u)}',shoulder(am,u),shoulder(bm,u)) for u in (-60,-90,-120)]+[('ear_tip_below_crown',shoulder(am,-82),shoulder(bm,-82))]
with (OUT/'limb_table.tsv').open('w') as f:
    print('place sprite model difference_percent',file=f)
    for k,p,q in rows: print(k,round(p,1),round(q,1),round((q/p-1)*100,1),file=f)
print((OUT/'limb_table.tsv').read_text()); o=Image.new('RGB',(1600,1440)); o.paste(ap,(0,0)); o.paste(im,(800,0)); o.save(OUT/'limb_table.png')
