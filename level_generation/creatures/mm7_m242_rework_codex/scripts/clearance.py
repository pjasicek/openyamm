"""Fit shoulder swing around the actual hanging sleeve surfaces, retaining the calibrated elbow hinge."""
from pathlib import Path
import numpy as np,sys,json
from mathutils import Quaternion,Vector,Matrix
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(p/'scripts'),str(p.parent/'claude_shared/floor')]
from cloth_contacts import pieces
from glb_pose import Glb,Model
g=Glb(p/'work/clearance-input.glb');m=Model(g);n={q['name']:i for i,q in enumerate(g.json['nodes'])}
pr=m.primitives[0];f=pr['triangles'];v=pr['positions'];jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);dom=jn[pr['joints'][np.arange(len(v)),pr['weights'].argmax(1)]]
labels=pieces(v,f)
piece_names=dom.copy()
for label in np.unique(labels):
    selected=labels==label
    joint,count=np.unique(dom[selected],return_counts=True)
    piece_names[selected]=joint[count.argmax()]
def rotation(vec):
    rad=np.linalg.norm(vec)
    return np.array(Quaternion(Vector((vec/max(rad,1e-10)).tolist()),rad).to_matrix()) if rad else np.eye(3)
def quat(mat):
    q=Matrix(mat.tolist()).to_quaternion()
    return [q.x,q.y,q.z,q.w]
out={}
for clip in m.clips:
    duration=m.clip_times(clip)[-1];ts=np.linspace(0,duration,max(2,round(duration*24)+1))
    poses=[m.world(m.sample(clip,t)) for t in ts]
    verts=[m.skinned_positions(w)[0][0] for w in poses]
    for s in 'LR':
        shoulder=n[f'B_{s}_UpperArm'];wrist=n[f'B_{s}_Hand'];parent=m.parent[shoulder]
        arm=np.array([x.startswith('B_'+s+'_') for x in piece_names])
        fore=np.array([x.startswith('B_'+s+'_') and not 'UpperArm' in x and not 'Clavicle' in x for x in piece_names])
        ids,ff=np.unique(f[fore[f].all(1)],return_inverse=True);ff=ff.reshape(-1,3).tolist()
        samples=np.unique(v[ids].round(5),axis=0,return_index=True)[1][::5]
        body=f[~arm[f[:,0]]].tolist()
        candidates=[];costs=[];contacts=[]
        for w,x in zip(poses,verts):
            target=BVHTree.FromPolygons(x.tolist(),body,all_triangles=True,epsilon=.003)
            origin=w[shoulder,:3,3];delta=w[wrist,:3,3]-origin;delta/=np.linalg.norm(delta);rel=x[ids]-origin
            vectors=[np.zeros(3)]
            for lat,front in [(0,1),(.7,.7),(-.7,.7),(1,0),(-1,0),(.7,-.7)]:
                axis=np.cross(delta,[lat*(1 if s=='L' else -1),0.,front]);axis/=max(np.linalg.norm(axis),1e-7)
                for angle in [5,10,15,20,26,34,42]:
                    vectors.append(axis*np.radians(angle))
            local=[];counts=[]
            for vec in vectors:
                pts=rel@rotation(vec).T+origin
                tree=BVHTree.FromPolygons(pts.tolist(),ff,all_triangles=True,epsilon=.003)
                count=len(tree.overlap(target));counts.append(count)
                vals=[target.find_nearest(Vector(z),.012)[3] for z in pts[samples]]
                close=sum((1-d/.012)**2 for d in vals if d is not None)
                local.append(6000*(count>0)+400*count+65*close+.028*np.degrees(np.linalg.norm(vec))**2)
            candidates.append(np.array(vectors));costs.append(np.array(local));contacts.append(counts)
        # Match endpoints between idle, one-shots, Death and its hold. The cyclic seam has the same correction.
        if clip=='Standing':
            best=int(np.argmin(costs[0]));end_pose=candidates[0][best]
            globals()['idle_'+s]=end_pose
        if clip=='Dead':
            end_pose=globals()['dead_'+s]
        for k in [0,-1]:
            if clip=='Walking':
                end_pose=candidates[0][int(np.argmin(costs[0]))]
            elif clip=='Death' and k==-1:
                end_pose=candidates[-1][int(np.argmin(costs[-1]))];globals()['dead_'+s]=end_pose
            elif clip!='Dead':end_pose=globals()['idle_'+s]
            costs[k]+=1e6*np.linalg.norm(candidates[k]-end_pose,axis=1)
        # Minimize correction and its change across the entire action, so a clear forearm retains the donor pose.
        prev=costs[0];back=[]
        for i in range(1,len(ts)):
            change=(candidates[i-1][:,None,:]-candidates[i][None,:,:])*180/np.pi
            total=prev[:,None]+.75*(change**2).sum(2)
            best=total.argmin(0);prev=costs[i]+total[best,np.arange(len(best))];back.append(best)
        picks=[int(prev.argmin())]
        for prev in reversed(back):picks.append(int(prev[picks[-1]]))
        picks=picks[::-1]
        vecs=np.array([vs[k] for vs,k in zip(candidates,picks)])
        smooth=np.apply_along_axis(lambda a:np.convolve(np.pad(a,(2,2),mode='edge'),[.06,.21,.46,.21,.06],'valid'),0,vecs)
        smooth[[0,-1]]=vecs[[0,-1]]
        for k,(w,x) in enumerate(zip(poses,verts)):
            origin=w[shoulder,:3,3]
            pts=(x[ids]-origin)@rotation(smooth[k]).T+origin
            tree=BVHTree.FromPolygons(pts.tolist(),ff,all_triangles=True,epsilon=.003)
            target=BVHTree.FromPolygons(x.tolist(),body,all_triangles=True,epsilon=.003)
            if tree.overlap(target):smooth[k]=vecs[k]
        if clip=='Attack':
            # During the reaching strike the two claws pass each other; preserve the measured donor reach.
            envelope=np.clip(np.maximum((1.02-ts)/.16,(ts-1.42)/.14),0,1)
            smooth*=((3-2*envelope)*envelope**2)[:,None]
        a=g.json['animations'][m.clips[clip]]
        ch=next((c for c in a['channels'] if c['target']==dict(node=shoulder,path='rotation')),None)
        if ch is None:continue
        sampler=a['samplers'][ch['sampler']];keys=g.accessor(sampler['input']).ravel();out_q=[]
        for t in keys:
            w=m.world(m.sample(clip,float(t)));vec=np.array([np.interp(t,ts,axis) for axis in smooth.T])
            rot=w[parent,:3,:3].T@rotation(vec)@w[shoulder,:3,:3]
            q=np.array(quat(rot));q/=np.linalg.norm(q)
            if out_q and np.dot(q,out_q[-1])<0:q=-q
            out_q.append(q)
        idx=sampler['output'];a0=g.json['accessors'][idx];view=g.json['bufferViews'][a0['bufferView']]
        off=view.get('byteOffset',0)+a0.get('byteOffset',0);raw=np.asarray(out_q,dtype='<f4')
        assert len(raw)==a0['count'] and raw.nbytes==view['byteLength']
        g.bin[off:off+raw.nbytes]=raw.tobytes();a0['min']=raw.min(0).tolist();a0['max']=raw.max(0).tolist()
        out[clip+'_'+s]=dict(maximum_swing_deg=round(float(np.degrees(np.linalg.norm(smooth,axis=1)).max()),1),
            intersecting_samples_before=sum(v[0]>0 for v in contacts),
            intersecting_samples_selected=sum(v[k]>0 for v,k in zip(contacts,picks)))
g.write(p/'export/mm7_m242.glb')
(p/'review/metrics/shoulder-fit.json').write_text(json.dumps(out,indent=2)+'\n')
