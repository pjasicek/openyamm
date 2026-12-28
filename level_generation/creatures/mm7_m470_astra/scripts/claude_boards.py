"""STOP A of the Claude round, everything in plain grey: sprite beside model, bake mesh beside game mesh, old bake mesh beside new, head from 1 m, films of the changed clip.
Usage: claude_boards.py [sprite] [detail] [before] [head] [film] [look]"""
import sys
jobs=(sys.argv[1:] or ['sprite','detail','before','head','film','look']) if __name__=='__main__' else []; sys.argv=sys.argv[:1]
import posed
from boards import *
TONE=dict(Metal=.36,Nail=.20,Hollow=.12,Leather=.40,Strap=.35,Cord=.26,Crest=.56,Ivory=.66,Eye=.70)
def tones(m): return np.repeat(A([TONE.get(str(k),.54) for k in m])[:,None],3,1).astype('f4')
posed.rgb[:]=tones(np.repeat([g.j['materials'][p['material']]['name'] for p in g.j['meshes'][0]['primitives']],[len(g.acc(p['indices']).reshape(-1,3)) for p in g.j['meshes'][0]['primitives']]))
def mesh(path):
    d=np.load(path); v=d['v'].astype(float)[:,[0,2,1]]*[1,-1,1]; f=d['f']; m=d['mat']; return v,f,tones(m),fast.vnormals(v,f)
def shot(q,view,res=640):
    v,f,c,n=q; a,e,at,s=view; return Image.fromarray((fast.draw(v,f,c,a,e,at,s,res,ss=2,N=n)*255).astype('u1'))
def game():
    v=shape.verts[:,[0,2,1]]*[.001,-.001,.001]; return v,shape.tri,tones(shape.materials),fast.vnormals(v,shape.tri)
VIEW=dict(front=('front',(0,3,(0,0,.88),1.86)),quarter=('45 degrees',(-42,4,(0,0,.88),1.86)),side=('side',(-90,3,(0,0,.88),1.86)),back=('back',(180,4,(0,0,.88),1.86)),
     hips=('hips and groin',(-22,3,(0,-.02,.93),.60)),seat=('seat',(162,3,(0,.02,.93),.60)),chest=('chest and lacing',(14,6,(0,-.05,1.20),.54)),knee=('knee, rings',(-48,3,(-.12,0,.50),.42)),
     cuff=('cuff',(-70,6,(-.35,.03,1.05),.34)),foot=('ankle and foot',(-58,14,(-.18,-.07,.09),.36)),mane=('mane, side',(-90,8,(0,.03,1.55),.55)),maneb=('mane, back',(180,8,(0,.05,1.50),.55)),arm=('arm',(150,5,(-.24,.02,1.28),.42)))
if 'sprite' in jobs:
    t,w=g.world('Standing'); x=skin(w,0); sprite(x,x[:,1].max())
if 'head' in jobs:
    t,w=g.world('Standing'); x=skin(w,0); board('head_1m',[(draw(x,a,0,[0,1.56,.03],.46,700,1.),f'game mesh from 1 m   {a} degrees') for a in (0,-45,-90,180)],4)
if 'detail' in jobs or 'before' in jobs:
    new=mesh(W/'detail_surface.npz')
if 'detail' in jobs:
    low=game(); board('detailed',[(shot(q,VIEW[k][1],700),f'{n}   {VIEW[k][0]}') for q,n in ((low,'game mesh'),(new,'detailed mesh')) for k in ('front','quarter','side','back')],4)
    board('detailed_close',[(shot(q,VIEW[k][1]),f'{n}   {VIEW[k][0]}') for ks in (('hips','seat','chest'),('knee','cuff','foot'),('mane','maneb','arm')) for q,n in ((low,'game mesh'),(new,'detailed mesh')) for k in ks],3)
if 'before' in jobs:
    old=mesh(P/'work/detail_surface.npz')
    for i,k in enumerate(('hips','seat','chest','knee','cuff','foot','mane','maneb','arm')):
        for n,q in (('before',old),('after',new)): shot(q,VIEW[k][1],720).save(P/f'review/claude/fixes/{k}_{n}.jpg',quality=86)
    board('before_after',[(shot(q,VIEW[k][1],560),f'{n}   {VIEW[k][0]}') for ks in (('hips','chest','knee','cuff'),('foot','maneb','mane','arm')) for n,q in (('BEFORE',old),('AFTER',new)) for k in ks],4)
if 'film' in jobs:
    pics=[]; t,w=g.world('Running')
    for a in (0,-90): pics+=[(draw(skin(w,i),a,0,(0,.9,0),2.06,340),f'Running {a}   {t[i]:.3f} s') for i in np.rint(np.linspace(0,88,9)).astype(int)[:8]]
    board('Running',pics,8); pics=[]
    for clip,fs,at,size in (('Attack',(0,9,13,17,19,22,24,30),(0,1.02,.42),2.23),('Death',(0,6,10,13,16,20,28,42),(0,.84,-.43),2.38)):
        t,w=g.world(clip)
        for a in (0,-90): pics+=[(draw(skin(w,i),a,0,at,size,340),f'{clip} {a}   f{i}') for i in fs]
    board('Attack_Death',pics,8)
if 'look' in jobs:
    pics=[]
    for role,frame in (('Standing',0),('Walking',7),('Attack',12),('Fidget',21)):
        t,w=g.world(role)
        for y,b in options(35,15)[1:]:
            x=skin(w,frame,y,b); at=x[select('Skull')].mean(0)-[0,.05,0]; pics.append((draw(x,180+y*.6,8,at,.62,420),f'{role}   turned {y} / {b}'))
    board('head_turns_back',pics,4)
