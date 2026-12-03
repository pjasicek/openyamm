"""Full, phase-aligned ABC vs candidate surface silhouette comparison."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parents[2]/'tools/mm9_import_discovery'),str(P.parent/'claude_shared/floor')]
from convert_abc_model import read_abc,source_animation_pose,matrix_from_transform,mesh_arrays_for_piece
from glb_pose import Model,Glb
d=read_abc(P/'work/HARPY.abc');m=Model(Glb(P/'export/mm6_hrp.glb'))
take={a.name:a for a in d.animations}
ib=np.linalg.inv(np.array([n.bind_matrix for n in d.nodes]));donor=[mesh_arrays_for_piece(p,0) for p in d.pieces]
sets=[('Standing','StandAir'),('Walking','Fly'),('Attack','HAttackAir1'),('Hit','WinceAir1'),('Death','DieAir1 / Fall1 / FallDown1')]
out=Image.new('RGB',(1400,len(sets)*198+32),'#18212a');dr=ImageDraw.Draw(out)
dr.text((10,7),'LoMM original (gold)     /     MM6 fitted (blue)     •     fixed orthographic camera per body',fill='white')
for j,(role,src) in enumerate(sets):
    y=34+j*198;dr.text((6,y+4),role+'   '+src,fill='white')
    for col,u in enumerate([0,.25,.5,1.181/1.75 if role=='Attack' else .75,1]):
        t=u*max(m.clip_times(role));s=u;name=src
        if role=='Attack':s=np.interp(u,[0,1.181/1.75,1],[0,.416/.8,1])
        if role=='Death':
            k=min(np.searchsorted([.36,.60,1.],u,side='right'),2);name=src.split(' / ')[k]
            edges=[0,.36,.60,1];s=(u-edges[k])/(edges[k+1]-edges[k])
        a=take[name];pose=source_animation_pose(d,a,s*a.keyframes[-1].time_ms/1000);world=np.array([matrix_from_transform(p) for p in pose])
        for i,n in enumerate(d.nodes):
            if n.parent_index is not None:world[i]=world[n.parent_index]@world[i]
        df=[]
        for piece in donor:
            pal=world@ib;v=piece['positions'];mm=np.einsum('vk,vkij->vij',piece['weights'],pal[piece['joints']])
            df.extend(np.einsum('vij,vj->vi',mm,np.c_[v,np.ones(len(v))])[:,:3].reshape(-1,3,3))
        mpos=m.skinned_positions(m.world(m.sample(role,t)));cf=np.concatenate([v[tr] for v,tr in mpos])
        # Each actor is viewed at its own fixed scale. Keep its origin and vertical motion across every phase.
        for side,faces,scale,cy,color in [(0,np.array(df),1.16,112,np.array([222,181,114])),(1,cf,53,146,np.array([130,197,223]))]:
            pts=faces.copy();xy=np.stack((.86*pts[:,:,0]-.51*pts[:,:,2],-pts[:,:,1]+.09*pts[:,:,2]),axis=-1)*scale
            xy += [col*280+70+side*140,y+cy]
            depth=pts[:,:,2].mean(1)*.86+pts[:,:,0].mean(1)*.51
            norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1.e-10)
            shade=(.50+.50*np.abs(norm@np.array([.3,.55,.77]))).clip(.4,1)
            for i in np.argsort(depth):dr.polygon([tuple(pt) for pt in xy[i]],fill=tuple((color*shade[i]).astype(int)))
        dr.text((col*280+75,y+174),f'{100*u:.0f}%   /   {name}',fill='#b9ccdb')
out.save(P/'review/motion/donor_shapes.jpg',quality=93)
