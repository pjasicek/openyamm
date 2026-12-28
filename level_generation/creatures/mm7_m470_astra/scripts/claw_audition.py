"""Donors of the claw blow on our own body and lunge, side by side: claw_audition.py <name> [recipe ...]; 'astra' = the drawn swing."""
import sys
ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
from claude_boards import *
import motion
from scipy.spatial.transform import Rotation as Ro
IDX=A(shape.skin.argmax(1)).ravel()
def pose_all(R,pos,i): return (np.einsum('vj,jab,vjb->va',shape.skin,R[i],shape.verts[:,None]-shape.rest[None])+shape.skin@pos[i])
Vm=shape.verts*.001; F_=shape.tri; col=tones(shape.materials)
def pic(x,a,e,at,size,res,persp=None):
    v=x[:,[0,2,1]]*[.001,-.001,.001]; return Image.fromarray((fast.draw(v,F_,col,a,e,(at[0],-at[2],at[1]),size,res,persp=persp,ss=2,N=fast.vnormals(v,F_))*255).astype('u1'))
if __name__=='__main__':
    fr=[6,9,11,13,15,16,17,18,19,20,21,22,23,24,25,26,28,31]; rows=[]
    for name in ARG[1:]:
        R,pos,t=motion.make('Attack','' if name=='astra' else name); X_=[pose_all(R,pos,i) for i in fr]
        for lab,fn in (('eye',lambda x:pic(x,0,0,(0,1.2,.3),1.9,250,2.15)),('3/4',lambda x:pic(x,-50,8,(0,1.0,.3),2.2,250)),('side',lambda x:pic(x,-90,2,(0,1.0,.35),2.3,250))): rows+=[(fn(x),f'{name} {lab} f{i}') for i,x in zip(fr,X_)]
    board(ARG[0],rows,len(fr))
