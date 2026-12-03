"""Fit a smooth shoulder offset where the exact MM9 outer-surface test finds MM7 hand contact."""
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

C = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(C/'claude_shared'), str(C/'claude_shared/floor'), str(C/'mm9_skeletonwarrior_claude/scripts')]
from glb_pose import Model
from detached_parts_audit import closest_on_triangles
from outer_surface import outer_faces


class BodySurface:
    def __init__(self, triangles):
        self.triangles = triangles
        self.tree = cKDTree(triangles.mean(axis=1))
        normal = np.cross(triangles[:,1]-triangles[:,0], triangles[:,2]-triangles[:,0])
        self.normal = normal/np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)

    def depth(self, points):
        pts = points[self.tree.query(points)[0]<.10]
        if len(pts)==0:
            return 0.
        _,near = self.tree.query(pts,k=40)
        faces = self.triangles[near.ravel()]
        repeated = np.repeat(pts,40,axis=0)
        closest,_ = closest_on_triangles(repeated,*faces.transpose(1,0,2))
        delta = (repeated-closest).reshape(-1,40,3)
        distance = np.linalg.norm(delta,axis=2)
        row = np.arange(len(pts))
        best = distance.argmin(axis=1)
        signed = -(delta[row,best]*self.normal[near[row,best]]).sum(axis=1)
        return np.maximum(0,np.where(distance[row,best] <= .06,signed,0.)).max()


def fit_contacts(g, review=False):
    m = Model(g)
    mesh = m.primitives[0]
    assert sum(p['skinned'] and p['node']==mesh['node'] for p in m.primitives)==1
    names = [n.get('name','') for n in g.json['nodes']]
    dominant = np.array([names[m.joints[j]] for j in mesh['joints'][np.arange(len(mesh['positions'])),mesh['weights'].argmax(axis=1)]])
    rest = m.skinned_positions(m.world({}))[0][0]
    triangles = mesh['triangles']
    roles=[('Attack','L'),('Fidget','L'),('FidgetLong','L'),('Death','R')]
    if review:
        from review_mesh import EXPORT,PROPS,Glb,geom
        sw=Glb(EXPORT/PROPS[0])
        sword_points=np.unique(geom(sw,sw.json['meshes'][0])[0]['POSITION'],axis=0)
        roles=[('Sprint','L'),('Attack','L'),('Hit','L'),('Fidget','L'),('FidgetLong','L'),('Death','L'),('Death','R')]
    for clip,side in roles:
        prefix = 'Bip01 '+side+' '
        upper = names.index(prefix+'UpperArm')
        distal = np.array([n.startswith(prefix) and n[len(prefix):].startswith(
            ('Forearm','Hand','Thumb','Index','Middle','Ring','Pinky','Finger')) for n in dominant])
        arm = distal | np.isin(dominant,[prefix+n for n in ('Clavicle','UpperArm','UpperArmTwist')])
        faces = np.where(~arm[triangles].any(axis=1))[0]
        faces = triangles[faces[outer_faces(rest,triangles,faces)]]
        a = g.json['animations'][m.clips[clip]]
        ch = next(c for c in a['channels'] if c['target']==dict(node=upper,path='rotation'))
        sampler = a['samplers'][ch['sampler']]
        times,quats = g.accessor(sampler['input'])[:,0],g.accessor(sampler['output']).copy()
        frames = []
        for t in times:
            w = m.world(m.sample(clip,float(t)))
            x = m.skinned_positions(w)[0][0]
            sh = w[upper,:3,3]
            pts = np.unique(x[distal],axis=0)
            if review and clip=='Death' and side=='R':
                sword=w[names.index('Sword')]
                pts=np.vstack([pts,sword_points@sword[:3,:3].T+sword[:3,3]])
            surface = BodySurface(x[faces])
            frames.append((sh,pts,w[m.parent[upper],:3,:3],surface,surface.depth(pts)))
        depth = np.array([frame[-1] for frame in frames])
        bad = np.flatnonzero(depth > (.006 if review else .009))
        # One continuous correction per contact. Keep shoulders stationary outside the contact interval.
        for group in np.split(bad,np.flatnonzero(np.diff(bad)>6)+1) if len(bad) else []:
            left,right = int(group[0]),int(group[-1])
            keys = np.arange(max(1,left-5),min(right+6,len(times)-1))
            amount = np.clip(1.-np.maximum(np.maximum(left-keys,keys-right),0)/5.,0,1)
            amount = amount**2*(3.-2.*amount)
            if clip=='Sprint':
                # A continuous shoulder swing preserves the running loop and clears its passing knee.
                keys=np.arange(len(times)); amount=np.ones(len(times))
            # Fit one anatomical swing with a continuous falloff and a single axis across the interval.
            sh,pts,_,_,_ = frames[group[len(group)//2]]
            lever = pts.mean(axis=0)-sh
            axes = np.cross(lever,np.array([[1,0,0],[0,1,0],[0,0,1],[1,0,1],[1,0,-1]]))
            axes /= np.maximum(np.linalg.norm(axes,axis=1)[:,None],1e-12)
            best = (depth[keys].max(), np.zeros(3))
            for degrees in (4,-4,8,-8,12,-12,18,-18,24,-24):
                for axis in axes:
                    v = axis*np.radians(degrees)
                    worst = 0.
                    for k,i in sorted(enumerate(keys),key=lambda pair:-depth[pair[1]]):
                        sh,pts,_,surface,_ = frames[i]
                        x = Rotation.from_rotvec(v*amount[k]).apply(pts-sh)+sh
                        worst = max(worst,surface.depth(x))
                        if worst >= best[0]:
                            break
                    if worst < best[0]:
                        best = worst,v.copy()
                    if worst < (.003 if review else .006):
                        break
                if best[0] < (.003 if review else .006):
                    break
            for i,weight in zip(keys,amount):
                parent = frames[i][2]
                delta = Rotation.from_rotvec(parent.T@best[1]*weight)
                quats[i] = (delta*Rotation.from_quat(quats[i])).as_quat()
            print(f'CONTACT {clip}/{side} frames {left}–{right}, peak {depth[keys].max()*1000:.1f} -> {best[0]*1000:.1f} mm, swing {np.degrees(np.linalg.norm(best[1])):.0f} deg',flush=True)
        sampler['output'] = g.append_accessor(quats,'VEC4')
