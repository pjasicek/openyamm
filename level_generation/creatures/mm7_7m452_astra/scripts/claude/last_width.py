"""last_width.py [rig.npz]: widths of arms per 2 cm in Walking 16 (right) and Standing 0 / Walking 16 (left), front and side, native pixels x4 as reviewer 1 used them, with the rest direction of the picture's axes"""
import sys
from kit import *
import skel
PX=4/9.17e-3/1e0*1e0      # display px per metre
def rows(b,c,s,clip,fr,out=True):
    r,p=c[clip]; r,p=r[fr],p[fr]; S,E,H=(b.pos[b.i[f'B_{s}_'+x]] for x in ('UpperArm','Forearm','Hand')); La,Lb=np.linalg.norm(E-S),np.linalg.norm(H-E)
    J=[b.i[n] for n in b.names if n.startswith(f'B_{s}_') and any(q in n for q in('UpperArm','Forearm','Hand','Finger','Clav'))]
    V=b.skin(r,p); f=b.f[b.tag=='Skin']; f=f[b.w[f][:,:,J].sum(2).min(1)>.6]; res={}
    t=np.linspace(0,1,9); 
    for nm,O,Q,L in (('up',S,E,La),('fo',E,H,Lb)):
        A,B_=p[b.i[f'B_{s}_'+('UpperArm' if nm=='up' else 'Forearm')]],p[b.i[f'B_{s}_'+('Forearm' if nm=='up' else 'Hand')]]
        for ax,vx in (('front',np.array([1.,0,0])),('side',np.array([0.,1,0]))):
            u=B_-A; g=np.array([0,0,1.]); d=np.array([u@vx,u@g]); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); P2=np.stack([V@vx,V@g],1)-np.array([A@vx,A@g]); ln=np.linalg.norm([u@vx,u@g])
            for x in np.arange(.02,L+.021,.02):
                y=x/L*ln; hits=[]
                q=P2[f]; a=q@d-y; b2=q@n
                for i,j in ((0,1),(1,2),(2,0)):
                    m=(a[:,i]<0)!=(a[:,j]<0); w=a[m,i]/(a[m,i]-a[m,j]); hits.append(b2[m,i]*(1-w)+b2[m,j]*w)
                h=np.concatenate(hits); h=h[np.abs(h)<.13]
                if len(h): res[(nm,ax,round(x*1e3))]=(np.ptp(h)*PX,)
    return res
if __name__=='__main__':
    b=Rig(sys.argv[1] if len(sys.argv)>1 else P/'work/claude/rig.npz'); c=clips(P/'work/claude/clips.npz')
    A=rows(b,c,'R','Walking',16); B=rows(b,c,'L','Walking',16); C=rows(b,c,'L','Standing',0)
    for nm in('up','fo'):
        for x in sorted({k[2] for k in A if k[0]==nm}): print(nm,f'{x:4d}',' R walk front %5.1f side %5.1f | L walk front %5.1f side %5.1f | L stand front %5.1f side %5.1f'%tuple(D.get((nm,a,x),(0,))[0] for D in(A,B,C) for a in('front','side')))
