"""backs.py <out.png> <look> <size> <levels> <az,el;az,el...> [z]: far meshes with every face that is seen from its back in red (the game does not draw it: a hole). V cut by vdist."""
import sys
from draw import *;from parts import W,vdist
from PIL import Image
out,t,size,lv,ae=sys.argv[1:6];z=float(sys.argv[6]) if len(sys.argv)>6 else 1.48;rows=[]
PAL=dict(CollarA=(.6,.4,.3),CollarB=(.45,.45,.9),StandB=(.3,.3,.7),CollarC=(.3,.3,.3),Chest=(.9,.6,.4),ChestC=(.9,.8,.7),Hair=(1,1,1),Underhair=(.9,.9,1.),Throat=(.8,.75,.5),Skull=(.7,.65,.6),Crown=(.5,.55,.6),Under=(.2,.5,.2),Lining=(.1,.3,.1))
for l in lv:
    q=np.load(W/f'wmesh{l}.npz');k=np.array([t in x for x in q['wear']]);f,m=q['f'][k],q['m'][k];mp=q['map'][k];v=q['v'].astype(float);cut=q['cut'][k];r=[]
    keep=~((mp=='vee')&(vdist(v[f].mean(1))>0));f,m=f[keep],m[keep];fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);c=np.array([PAL.get(x,(.5,.65,.55)) for x in m])
    for p in ae.split(';'):
        az,el=map(float,p.split(','));a,e=np.radians([az,el]);d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);c2=np.where((fn@d<0)[:,None],[1.,0,0],c);r.append(shoot(soup([dict(v=v,f=f,n=np.repeat(unit(fn)[:,None],3,1),uv=np.zeros((len(f),3,2)),tex=WHITE,tint=c2)]),az,el,(0,-.02,z),float(size),480,ss=1))
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows)).save(out)
