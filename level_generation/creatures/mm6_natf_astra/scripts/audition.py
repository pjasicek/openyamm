from anim import *
from geo import sheet,view
out=P/'work/film'
col=r.g['col'][r.g['part'][F[:,0]]]
def preview(v,az=0,**kw): return view(v,F,col,az,**kw)
sheet([preview(r.V,a,res=670,wh=.72,size=1.81,at=[0,0,.865]) for a in [0,-57,175]],3,out/'cage.png')
sheet([preview(r.V,a,res=445,size=.36,at=[0,-.045,1.58],ss=2,cull=True) for a in [0,45,90]],3,out/'face.png')
for s in 'LR':print(s,BR[ix['B_'+s+'_Hand']].round(2))
for name,(don,*clips) in DK.items():
    d=rt.Donor(r,don)
    cells=[]
    for clip in clips:
        R,root,t=d.get(clip)
        idx=np.round(np.linspace(0,len(t)-1,7)).astype(int)
        R,root=R[idx],root[idx]
        for s in 'LR':
            hand(R,s,[-1 if s=='R' else 1,0,0])
            fingers(R,s,0)
        twists(R)
        for i in range(ix['B_Loin1'],len(NM)): R[:,i]=R[:,r.par[i]]@BR[r.par[i]].T@BR[i]
        p=r.fk(R,root)
        for v in r.skin(R,p):
            v[:,2]-=v[SOLE,2].min()
            cells.append(preview(v,-30,res=168,wh=.9167,ss=1,at=[0,0,.83],size=2.1))
    sheet(cells,7,out/f'{name}.png')
