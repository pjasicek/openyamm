"""posepic.py <out.png> <a|b|c> <size> <az,el> <clip:frame[:yaw:pitch]> ...: grey pictures of poses, camera on the neck"""
import sys
import grey;from grey import *;from posed import Pose
SP=W.parent/'tmp';out,t,size,ae=sys.argv[1:5];ae=[tuple(map(float,x.split(','))) for x in ae.split(';')]
qq=dict(q);qq.update(v=N['v'],n=N['n'],j=N['j'],w=N['w']);np.savez(SP/'pose_body.npz',**qq);B=Pose(0,npz=SP/'pose_body.npz');X_=Pose(0,npz=W/'extra.npz');rows=[]
for c in sys.argv[5:]:
    p=c.split(':');look=(float(p[2]),float(p[3])) if len(p)>2 else None;_,g=B.clip(p[0],look);_,h=X_.clip(p[0],look);i=int(p[1]);vb,vx=g(i),h(i);k=np.unique(f[m=='Throat']);c0=vb[k].mean(0)
    def nrm(v2,ff,n0,v0):   # normals turned with the faces
        a=lambda x:unit(np.cross(x[ff[:,1]]-x[ff[:,0]],x[ff[:,2]]-x[ff[:,0]]));o=np.zeros_like(v2);fn=a(v2)
        for k_ in range(3):np.add.at(o,ff[:,k_],fn)
        key=np.unique(np.round(v0*1e5),axis=0,return_inverse=True)[1].ravel();s=np.zeros((key.max()+1,3));np.add.at(s,key,o);return unit(s[key])
    grey.n=nrm(vb,f,N['n'],v);Xn=nrm(vx,X['f'],X['n'],X['v']);grey.X={'f':X['f'],'n':Xn,'v':X['v']};S=body(t,vb,vx);rows.append(np.hstack([shoot(S,a,e,c0,float(size),520,occ=8) for a,e in ae]))
Image.fromarray(np.vstack(rows)).save(out)
