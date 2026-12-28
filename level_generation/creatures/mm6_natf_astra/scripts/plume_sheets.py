"""Plain pictures of single feathers and single locks of fur for the picture model to paint over: plume_sheets.py -> work/repaint/plume_<sheet>.png and work/repaint/plumes.json (place of every piece).
Every piece has the outline of its mesh part (plumes.py), a little fuller, so that the painted material covers every texel. plume_paint.py lays the painted pieces on the mesh by the pieces' own coordinates."""
import json
from geo import *
from plumes import outline,LOCKS
from PIL import Image,ImageDraw
from scipy.interpolate import PchipInterpolator
O=P/'work/repaint'; S=1254; K=2; BG=tuple(int(255*c) for c in (.16,.215,.30))
def full(kind,n=60):
    """right and left edge as smooth curves: (t, half width) that hold the polygon inside"""
    if kind<0: t=np.array([0,.10,.25,.42,.60,.78,.90,.97,1.]); w=np.array([.55,.80,1.0,1.07,1.05,.88,.58,.30,.0]); return PchipInterpolator(t,w)
    xs,wide,_=LOCKS[kind]; return PchipInterpolator([*xs,1.02],[*np.array(wide)*1.05,.62])
def place(kind,box):
    """x half widths, t -> picture"""
    x0,y0,x1,y1=box; hw=(x1-x0)/2/1.09; return lambda p: np.c_[(x0+x1)/2+np.asarray(p)[:,0]*hw,y0+np.asarray(p)[:,1]*(y1-y0)]
rng=np.random.default_rng(4); J={}
def sheet_(name,kinds,cols,rows,ratio):
    """ratio: length to full width of a piece"""
    im=Image.new('RGB',(S*K,S*K),BG); d=ImageDraw.Draw(im); L=[]; ch=(S-40)/rows; h=ch-34; w=h/ratio*1.09; gap=(S-40-cols*w)/(cols+1); assert gap>8,(name,gap)
    for q,kind in enumerate(kinds):
        c,r=q%cols,q//cols; x0=20+gap+c*(w+gap); y0=20+r*ch+17; box=(x0,y0,x0+w,y0+h); to=place(kind,box); L.append(dict(kind=int(kind),box=[round(float(v),2) for v in box])); g=full(kind); draw=lambda p,**k: d.polygon([tuple(v*K) for v in to(p)],**k); t=np.linspace(0,1,80); base=(158,155,161) if kind<0 else (172,168,163)
        if kind<0:
            W=g(t); draw(np.r_[np.c_[-W,t],np.c_[W,t][::-1]],fill=base)
            s=to(np.c_[0*t,t*.97]); d.line([tuple(v*K) for v in s],fill=(214,208,198),width=int(3.2*K))
        else:
            (xa,ta),(xb,tb)=LOCKS[kind][2]; t2=LOCKS[kind][0][-1]; tt=t[t<=t2]; W=g(tt); cr=.05; lim=W[-1]
            A=lambda x,te: [(x,te)]
            p=[*zip(-W,tt),(-lim*.86,t2+(ta-t2)*.45),(xa-.05,ta),(xa+.10,ta-.01),(xa*.35+.02,t2+(ta-t2)*.35),(0,t2+.015),(xb*.45,t2+(tb-t2)*.35),(xb-.10,tb-.01),(xb+.05,tb),(lim*.86,t2+(tb-t2)*.45),*list(zip(W,tt))[::-1]]; draw(np.array(p),fill=base)
            for u in np.linspace(-.8,.8,11):      # the run of the hair: towards the two points
                e=(xa,ta) if u<0 else (xb,tb); q_=np.linspace(0,1,20); x=u*g(np.minimum(q_*e[1],t2))*(1-ss(.45,1,q_))+e[0]*ss(.45,1,q_)+u*.10*ss(.45,1,q_); s=to(np.c_[x,q_*e[1]*.985]); v=int(rng.choice([-26,-16,14,24])); d.line([tuple(z*K) for z in s],fill=tuple(b+v for b in base),width=int(rng.uniform(2,4)*K))
    im.resize((S,S),Image.LANCZOS).save(O/f'plume_{name}.png'); J[name]=L; print(name,len(kinds),'pieces of',round(w),'x',round(h),'px')
if __name__=='__main__':
    for n in 'ab': sheet_('feather_'+n,[-1]*12,6,2,3.35)
    sheet_('lock_a',[0,1,2,3]*2,4,2,2.55); sheet_('lock_b',[2,3,0,1]*2,4,2,2.55)
    # two full pictures of the soft layers below: only the run of the hair is given
    for n,base in (('fur',(122,116,110)),('down',(120,117,122))):
        a=np.zeros((S,S)); r=np.random.default_rng(3)
        im=Image.new('RGB',(S,S),base); d=ImageDraw.Draw(im)
        for _ in range(900):
            x,y=r.uniform(-20,S+20),r.uniform(-120,S); l=r.uniform(90,190); b=r.uniform(-16,16); v=int(r.uniform(-34,34)); d.line([(x,y),(x+b*.4,y+l*.5),(x+b,y+l)],fill=tuple(c+v for c in base),width=int(r.uniform(3,9)))
        im.save(O/f'plume_{n}.png')
    (O/'plumes.json').write_text(json.dumps(J))
