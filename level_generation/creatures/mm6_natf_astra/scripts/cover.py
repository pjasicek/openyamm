"""Cover of breast and hips: cover.py <glb before> <glb now>: both meshes in the SAME clips (now's), every frame of every clip, eight directions level, six from below and two from above. Pixels of bare skin at equal scale; hip = skin moved by the pelvis or by the upper thigh near the hip joint, trunk = skin moved by spine and clavicles, chest = front of the trunk between breast piece top and bottom."""
import sys
from stage import *
from rast import _l
from multiprocessing import get_context
VW=[(a,0) for a in range(0,360,45)]+[(a,-40) for a in range(0,360,60)]+[(0,45),(180,45)]; R=700; CL=['Standing','Fidget','Walk2','Jog','Sprint','Attack','Hit','Cast','Death','Dead']
NOARM='--noarm' in sys.argv      # without arms, cape and cuff: what the breast piece and the pelt alone cover
A_,B_=Stage(Path(sys.argv[1]),{}),Stage(Path(sys.argv[2]),{})
if NOARM:
    for s_ in (A_,B_): o_=s_.own.astype(str); l_=s_.labels.astype(str); a_=np.isin(o_,[f'B_{q}_{n}' for q in 'LR' for n in ('UpperArm','UpperArmTwist','Forearm','ForearmTwist','Hand')])|(np.char.find(o_,'Finger')>=0)|np.char.startswith(l_,'Cap')|np.char.startswith(l_,'Cuff'); s_.f=s_.f[~a_[s_.f].any(1)]
def kinds(s):
    L=s.labels.astype(str); own=s.own.astype(str); x=s.v[:,:3]@C.T; lo,hi=x[:,2].min(),x[:,2].max(); u=(x[:,2]-lo)/(hi-lo); skin=np.isin(L,['Skin','Back','Armour']); k=np.zeros(len(L),int); hj=[C@np.linalg.inv(s.ib[s.names.index(f'B_{q}_Thigh')])[:3,3] for q in 'LR']; near=np.min([np.linalg.norm(x-h,axis=1) for h in hj],0)<.125
    k[skin&((own=='B_Pelvis')|(np.char.find(own,'Thigh')>=0)&near)]=1; k[skin&np.isin(own,['B_Spine','B_Spine1','B_Spine2','B_L_Clavicle','B_R_Clavicle','B_ChestPlate.R'])]=2; k[(k==2)&(x[:,2]>1.17)&(x[:,2]<1.34)]=3; return k
KD=kinds(A_)      # the same points count on both meshes: the weights of the armpit changed, the places did not
def run(c):
    out=[]; A_.load(c); B_.load(c); assert len(A_.t)==len(B_.t)
    for i in range(0,len(B_.t)):
        row=[]
        for s in (A_,B_):
            kd=KD if len(s.v)==len(KD) else kinds(s); v=np.asarray(s.pose(i),float); nn=np.cross(v[s.f[:,1]]-v[s.f[:,0]],v[s.f[:,2]]-v[s.f[:,0]]); m=s.point('B_Spine',i); S=R/1.5; fk=kd[s.f].min(1); tot=[]
            for a,e in VW:
                a,e=np.radians([a,e]); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); u=np.cross(d,r); q=v-m; p=np.ascontiguousarray(np.c_[R/2+q@r*S,R/2-q@u*S,-(q@d)],'f4'); k=np.flatnonzero(nn@d>0); f=np.ascontiguousarray(s.f[k],'i4'); z=np.empty(R*R,'f4'); ix=np.empty(R*R,'i4'); bc=np.zeros((R*R,3),'f4'); _l.rast(ptr(p),ptr(f),len(f),R,R,ptr(z),ptr(ix),ptr(bc)); tot.append(np.bincount(fk[k[ix[ix>=0]]],minlength=4)[1:])
            row.append(tot)
        out.append(row)
    return c,np.array(out)
if __name__=='__main__':
    with get_context('fork').Pool(5) as p: res=p.map(run,CL,1)
    print('pixels of bare skin, 2.1 mm each; per frame sum over the directions; before -> now, mean; largest growth of one frame (key), of one picture (key, direction)')
    for c,x in res:
        for j,n in enumerate(('hip','belly and back','breast height')):
            for g,ids in (('level and above',[*range(8),14,15]),('below',range(8,14))):
                a,b=x[:,0][:,list(ids),j],x[:,1][:,list(ids),j]; D=(b-a); s=D.sum(1); q=np.unravel_index(D.argmax(),D.shape); print(f'{c:9s}{n:15s}{g:16s}{a.sum(1).mean():8.0f} ->{b.sum(1).mean():8.0f}   {int(s.max()):6d} (key {int(s.argmax())})   {int(D.max()):6d} (key {q[0]}, {VW[list(ids)[q[1]]]})')
    np.savez(P/'work/tmp/cover.npz',**{c:x for c,x in res})
