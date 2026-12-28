"""Looking up from the feet in the fall: rays from below through the space between seat and coat; share that meets no front face at all although it passes inside the coat's hem (sky seen), Death frames 11-23"""
import sys, math; A_=sys.argv[1:]; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('seatgap.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
OLD='old' in A_
if OLD: G_=np.load(P/'work/tmp/before_panel1/final.npz'); V,W=G_['v'],G_['w']
d=np.load(P/('work/tmp/before_panel1/fin_Death.npz' if OLD else 'work/fin_Death.npz')); q=skin(d['R'],d['p'],d['s']); T=fs('Coat','Breeches','Belt','Lining','Mail','Boot','Bone','Skull','Jaw','Glove','Shoe','Band'); hem=fs('Coat.skirt')
def hits(o,D,tri,front):
    a,b,c=tri[:,0],tri[:,1],tri[:,2]; e1,e2=b-a,c-a; n=np.cross(e1,e2); k=(n@D)<0 if front else np.ones(len(a),bool); a,e1,e2=a[k],e1[k],e2[k]; h=np.cross(D,e2); de=(e1*h).sum(1); ok=np.abs(de)>1e-12; a,e1,e2,h,de=a[ok],e1[ok],e2[ok],h[ok],de[ok]; s=o[:,None]-a[None]; u=(s*h).sum(2)/de; Q=np.cross(s,e1[None]); v=(Q@D)/de; t=(Q*e2[None]).sum(2)/de; return ((u>=0)&(v>=0)&(u+v<=1)&(t>0)).any(1)
for f in (17,21):
    for el in (5,):
        D=np.array([0,math.cos(math.radians(el)),-math.sin(math.radians(el))]) if 'math' in globals() else np.array([0,.9962,-.0872]); tri=q[f][T]; h_=q[f][hem]; lo,hi=h_.reshape(-1,3).min(0),h_.reshape(-1,3).max(0); g=np.stack(np.meshgrid(np.arange(lo[0],hi[0],.004),np.arange(0.0,hi[2],.004)),-1).reshape(-1,2); o=np.c_[g[:,0],np.full(len(g),-2.0),g[:,1]+2*math.tan(math.radians(el))] if 'math' in globals() else np.c_[g[:,0],np.full(len(g),-2.),g[:,1]+.175]
        back=hits(o,D,tri,False); fr=hits(o,D,tri,True); print('f',f,'rays through cloth',int(back.sum()),'sky seen through',int((back&~fr).sum()), 'where x, z (mm)', [(int(a*1000),int(b*1000)) for a,b in g[back&~fr][::12]], flush=True)
