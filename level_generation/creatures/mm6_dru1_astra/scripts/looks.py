"""Sample the shared aim transform on the moving take, including its half-turn through the neck."""
from poses import *
data=np.load(w/'motion.npz')
par=data['parents']
tiles=[]
labels=[]
sweep=[(45,20),(-45,-20),(60,-35),(-60,35)]
protected=np.unique(np.r_[part('Face','Roll'),np.flatnonzero(W[:,idx(head)]==1)])
for k,frame in zip(roles,[73,15,28,42,50,8,56,35,0]):
    for yaw_angle,pitch in sweep:
        p=data[k+'X'][frame]
        r=data[k+'R'][frame]
        turn=rot(Z,np.deg2rad(yaw_angle))@rot(X,-np.deg2rad(pitch))
        half=slerp(I,turn,.5)
        for key in [neck,head]:
            i=idx(key)
            family=[i]
            for j,parent in enumerate(par):
                if parent in family:family.append(j)
            p[family]=(p[family]-p[i])@half.T+p[i]
            r[family]=half@r[family]
        v=skin(p,r)
        local=(v[protected]-p[idx(head)])@r[idx(head)]
        assert abs(local+H[idx(head)]-V[protected]).max()<.00005
        center=p[idx(head)]+.042*Z
        tiles.append(pose(v,yaw_angle,center,.51,(264,232),1.15))
        labels.append(f'{k}   {yaw_angle:+} / {pitch:+}')
mosaic(tiles,4,'s2b/aim',labels)
