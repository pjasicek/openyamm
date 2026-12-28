"""outline.py: outline of the posed game mesh over the sprite at equal height (front, three-quarter, side, back). Picture outline_over_sprite.png and outline.txt: left and right edge at 16 heights, model minus sprite, mm (+ = model further out)."""
from thickness import *
from PIL import ImageFilter
K=.5; R=[]; L=[]; HT=[('cap',1700),('ears',1610),('cheeks',1560),('jaw',1510),('collar',1465),('shoulder line',1420),('shoulders',1360),('upper arm',1250),('elbow',1130),('belly',1040),('belt',925),('hands',830),('skirt',650),('skirt low',450),('hem',330),('boots',120),('soles',25)]
for view,i,az in (('front',0,0),('three-quarter',1,-45),('side',2,-90),('back',4,180)):
    im,_=native(i); a,b=masks(i,az); hh=int(H*K)
    def fit(m): return np.array(Image.fromarray(m).resize((round(m.shape[1]*hh/m.shape[0]),hh),Image.NEAREST))
    s,q=fit(a),fit(b); rgb=im.convert('RGB').resize((s.shape[1],hh),Image.NEAREST)
    def ctr(m): r=m[int((H-60)/H*hh):]; x=np.flatnonzero(r.any(0)); r2=m[int(.05*hh):int(.12*hh)]; y=np.flatnonzero(r2.any(0)); return (y[0]+y[-1])/2   # laid over each other at the cap
    W=int(1.0*1000*K)+80; c=W//2; dx=round(c-ctr(s)),round(c-ctr(q)); big=np.zeros((hh+20,W),bool); 
    def put(m,d): o=np.zeros((hh+20,W),bool); x0=max(0,d); x1=min(W,d+m.shape[1]); o[10:10+hh,x0:x1]=m[:,x0-d:x1-d]; return o
    S,Q=put(s,dx[0]),put(q,dx[1]); base=Image.new('RGB',(W,hh+20),(96,104,112)); base.paste(rgb,(dx[0],10),Image.fromarray(s)); arr=np.array(base)
    edge=np.array(Image.fromarray(Q).convert('L').filter(ImageFilter.MaxFilter(5)))>0; edge&=~Q
    arr[Q&~S]=(arr[Q&~S]*.4+np.array([255,60,60])*.6).astype('u1'); arr[S&~Q]=(arr[S&~Q]*.4+np.array([60,120,255])*.6).astype('u1'); arr[edge]=(255,230,60)
    o=Image.fromarray(arr); ImageDraw.Draw(o).text((6,4),view,font=font(18),fill='white'); R.append(o)
    for n_,z in HT:
        y=10+int((H-z)/H*hh); e=[np.flatnonzero(m[y]) for m in (S,Q)]; L.append(f'{view:14s} {n_:14s} z {z:4d}  left {(e[0][0]-e[1][0])/K:+5.0f}  right {(e[1][-1]-e[0][-1])/K:+5.0f}  width {100*((e[1][-1]-e[1][0])/(e[0][-1]-e[0][0])-1):+4.0f}%')
o=Image.new('RGB',(sum(r.width for r in R),R[0].height)); x=0
for r in R: o.paste(r,(x,0)); x+=r.width
o.save(P/'review/claude/stopC1/outline_over_sprite.png'); (P/'review/claude/stopA2/outline.txt').write_text('\n'.join(L)+'\n'); print('\n'.join(L)); print(o.size)
