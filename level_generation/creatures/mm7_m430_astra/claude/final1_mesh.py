"""final1_mesh.py: repairs of the one final review on the frozen near model: hem without plate, claws on the free hand. Same triangles, same UV places; reads work/claude/frozen1, writes work/claude/{mesh0,geo_Head,geo_Body}.npz and frozen/"""
import numpy as np
from pathlib import Path
import mesh
from mesh import A,unit
P=Path(__file__).resolve().parents[1];F=P/'work/claude/frozen1';O=P/'work/claude'
q=dict(np.load(F/'mesh0.npz'));G={w:dict(np.load(F/f'geo_{w}.npz')) for w in('Head','Body')};v0=q['v'].copy();v=q['v'].copy();n=q['n'].copy();f,m=q['f'],q['m']
def parts(foot,inner):
    mesh.FOOT=foot;M=mesh.Mesh();mesh.skirt(M,64,list(range(12)),5,(26,inner));return [p for p in M.p if p[0]=='Lining']
mesh.JOIN=False;old=parts(.35,[8,130,300,470,610]);mesh.JOIN=True;
FOOT=3.6;new=parts(FOOT,[165,240,340,470,610]);X0=np.vstack([p[1] for p in old]);X1=np.vstack([p[1] for p in new]);W1=np.vstack([p[3] for p in new]);u=np.unique(f[m=='Lining']);a=u.min()
while a<len(v) and abs(v[a:a+len(X0)]-X0).max()>1e-4:a+=-1 if a>u.min()-3 else 10**9
assert abs(v[a:a+len(X0)]-X0).max()<1e-4,'lining not found';r=slice(a,a+len(X0));v[r]=X1;j=np.argsort(-W1,1)[:,:4];w=np.take_along_axis(W1,j,1);q['j'][r]=j;q['w'][r]=w/w.sum(1,keepdims=True)
k=np.flatnonzero(m=='Lining');fn=np.cross(v[f[k,1]]-v[f[k,0]],v[f[k,2]]-v[f[k,0]]);f0=np.cross(v0[f[k,1]]-v0[f[k,0]],v0[f[k,2]]-v0[f[k,0]]);bad=(np.linalg.norm(fn,axis=1)<1e-9)
nn=np.zeros_like(v);[np.add.at(nn,f[k,i],fn) for i in range(3)];uu=np.unique(f[k]);n[uu]=unit(nn[uu]);print('lining: faces',len(k),'without area',int(bad.sum()),'lowest z mm',round(v[r][:,2].min()*1000,1))
# claws: three-sided, two steps, hooked towards the palm
from clips import names,rest
jx=names.index;V=[];FF=[];NN=[];J=[];SRC=[];b=G['Body'];nail=np.flatnonzero(b['m']=='LNail');L=.036
for d in range(5):
    p0,p1,p2=[rest[jx(f'B_L_Finger{d}{i}')] for i in range(3)];ids=np.unique(f[np.isin(m,['LDigit','LNail'])]);mine=ids[(q['j'][ids]==jx(f'B_L_Finger{d}2')).any(1)&(np.where(q['j'][ids]==jx(f'B_L_Finger{d}2'),q['w'][ids],0).sum(1)>.6)]
    ax=unit(v0[mine].mean(0)-p2);s=(v0[mine]-p2)@ax;tip=mine[s>s.max()-.006];ax=unit(v0[tip].mean(0)-p2);end=((v0[mine]-p2)@ax).max();near=mine[(v0[mine]-p2)@ax>end-.011];c=v0[near].mean(0);rad=np.linalg.norm((v0[near]-c)-((v0[near]-c)@ax)[:,None]*ax,axis=1).mean()
    curl=unit(p2-p1)-unit(p1-p0);curl=curl-(curl@ax)*ax;ref=np.array([0,-.2,-1.]);curl=unit(curl if np.linalg.norm(curl)>.05 else ref-(ref@ax)*ax);back=np.array([0,-.4,1.]);side=unit(np.cross(ax,curl));rr=min(max(.72*rad,.0036),.0052)
    ring=lambda o,x,g:[o+x*(np.cos(t)*-curl*g+np.sin(t)*side) for t in np.radians([0,120,240])]
    base=p2+ax*(end-.007);base=base+((c-base)-((c-base)@ax)*ax)*.8;R=ring(base,rr,1.)+ring(base+ax*(.55*L)+curl*.0015,rr*.70,1.)+[base+ax*L*1.04+curl*.0095];o=len(v)+len(V)
    fc=[(o+i,o+(i+1)%3,o+3+(i+1)%3) for i in range(3)]+[(o+i,o+3+(i+1)%3,o+3+i) for i in range(3)]+[(o+3+i,o+3+(i+1)%3,o+6) for i in range(3)];R=A(R);cc=R.mean(0)
    def vol(T):return sum(np.dot(R[a-o]-cc,np.cross(R[b_-o]-cc,R[c_-o]-cc)) for a,b_,c_ in T)
    signs=[np.dot(np.cross(R[b_-o]-R[a-o],R[c_-o]-R[a-o]),R[[a-o,b_-o,c_-o]].mean(0)-(base+ax*((R[[a-o,b_-o,c_-o]].mean(0)-base)@ax)+curl*np.interp((R[[a-o,b_-o,c_-o]].mean(0)-base)@ax,[0,.55*L,1.04*L],[0,.0015,.0095]))) for a,b_,c_ in fc]
    if vol(fc)<0:fc=[(t[0],t[2],t[1]) for t in fc];signs=[-x for x in signs]
    print('claw faces turned in:',sum(x<=0 for x in signs));V+=list(R);FF+=fc;J+=[jx(f'B_L_Finger{d}2')]*7
    e=[i for i in nail if np.linalg.norm(v0[b['f'][i]].mean(0)-c)<.02];SRC+=[e[0] if e else nail[0]]*9;print('claw',d,'radius mm',round(rr*1000,1),'tip',R[-1].round(3),'nail faces near',len(e))
V,FF=A(V),A(FF);vn=np.zeros((len(V),3));fnn=np.cross(V[FF[:,1]-len(v)]-V[FF[:,0]-len(v)],V[FF[:,2]-len(v)]-V[FF[:,0]-len(v)]);[np.add.at(vn,FF[:,i]-len(v),fnn) for i in range(3)];vn=unit(vn);nv=len(v)
q['v']=np.vstack([v,V]);q['n']=np.vstack([n,vn]);q['f']=np.vstack([f,FF]);q['m']=np.r_[m,['LNail']*len(FF)].astype(m.dtype);q['map']=np.r_[q['map'],['']*len(FF)].astype(q['map'].dtype);q['uv']=np.vstack([q['uv'],np.zeros((len(V),2))]);q['j']=np.vstack([q['j'],np.c_[J,J,J,J]]);q['w']=np.vstack([q['w'],np.tile([1.,0,0,0],(len(V),1))])
for w,g in G.items():
    li=g['m']=='Lining';g['n'][li]=n[g['src'][li]];g['v']=q['v']
g=G['Body'];S=A(SRC);cen=g['uv'][S].mean(1,keepdims=True);g['uv']=np.concatenate([g['uv'],cen+(g['uv'][S]-cen)*.6]);g['f']=np.vstack([g['f'],FF]);g['src']=np.vstack([g['src'],FF]);g['n']=np.concatenate([g['n'],vn[FF-nv]]);g['m']=np.r_[g['m'],['LNail']*len(FF)].astype(g['m'].dtype);g['map']=np.r_[g['map'],['']*len(FF)].astype(g['map'].dtype);g['cut']=np.concatenate([g['cut'],np.zeros((len(FF),3,2),g['cut'].dtype)]);g['fid']=np.r_[g['fid'],np.arange(len(f),len(f)+len(FF))]
for d in(O,O/'frozen'):
    for nme,x in(('mesh0',q),('geo_Head',G['Head']),('geo_Body',G['Body'])):
        t=d/f'{nme}.new.npz';np.savez(t,**x);t.replace(d/f'{nme}.npz')
print('triangles',len(q['f']))
