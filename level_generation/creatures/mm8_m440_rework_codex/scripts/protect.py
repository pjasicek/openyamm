"""Find the actual shaft-contact faces in the posed right palm, plus representative free-hand and head extrema."""
from measure import P,OUT,Model,Glb,contact_patches
from scipy.spatial import cKDTree
import numpy as np
m=Model(Glb(OUT));p=m.primitives[0];j=m.glb.json['nodes']
ix={n['name']:i for i,n in enumerate(j)};w=m.world(m.sample('Standing',0));sock=w[ix['Club']]
xyz=m.skinned_positions(w)[0][0];local=(xyz-sock[:3,3])@sock[:3,:3]
patches,dist=contact_patches(m,xyz,sock)
names=np.array([j[i]['name'] for i in m.joints]);lab=names[p['joints'][np.arange(len(xyz)),p['weights'].argmax(1)]]
hand=np.char.startswith(lab,'B_R_Finger')|(lab=='B_R_Hand')
sel=np.zeros(len(xyz),bool)
for inds,bary in patches.values():sel[np.unique(inds)]=True
sel[np.flatnonzero(hand)[dist(local[hand])<.006]]=True
# Keep each digit's bend, palm span and major head/profile extrema at 72 px.
for name in set(lab):
    if 'Finger' not in name and name not in ('B_L_Hand','B_R_Hand','B_Head','B_L_Clavicle','B_R_Clavicle'):continue
    ids=np.flatnonzero(lab==name);pos=p['positions'][ids]
    for v in ([1,0,0],[0,1,0],[0,0,1],[.55,.5,.5],[-.55,.5,.5]):
        proj=pos@v;sel[ids[[proj.argmin(),proj.argmax()]]]=True
left_palm=np.flatnonzero(sel&(np.char.startswith(lab,'B_L_Finger')|(lab=='B_L_Hand')))
faces=p['triangles'];sel[np.unique(faces[np.isin(faces,left_palm).any(1)])]=True
sel|=p['positions'][:,1]<.011
np.save(P/'work/far/contact-vertices.npy',p['positions'][sel])
print('Far contact and silhouette locations',len(np.unique(p['positions'][sel].round(5),axis=0)))
