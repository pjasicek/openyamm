"""Refine the two native arrow seats on existing plate faces and transfer the local LOD0 skin."""
import numpy as np
from scipy.spatial import Delaunay
from review_mesh import geom,put,simplify,limb_extrema,P
from review_motion import unit
import json

def fit_mount_surfaces(g):
    meshes=g.json['meshes']; high,faces=geom(g,meshes[0])
    names=np.array([g.json['nodes'][i]['name'] for i in g.json['skins'][0]['joints']])
    trunk=np.array([name.startswith('Bip01 Spine') or name in ('Bip01 Neck','Bip01 Pelvis') for name in names])
    anchors=json.loads((P/'review/metrics/arrow-anchors.json').read_text())
    for level in range(1,4):
        a,f=geom(g,meshes[level]); protected=set()
        for node,anchor in anchors.items():
            socket=int(np.flatnonzero(names==node)[0])
            vertices=np.array(anchor['plate_face']); tri=high['POSITION'][vertices]
            center=np.array(anchor['plate_bary'])@tri
            ex=unit(tri[1]-tri[0]); n=unit(np.cross(ex,tri[2]-tri[0])); ey=np.cross(n,ex)
            axes=np.array([ex,ey,n]).T
            def coords(x): return (x-center)@axes
            h=coords(high['POSITION']); low=coords(a['POSITION']); ht=h[faces]; lt=low[f]
            def panel(data,t,geo):
                normal=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
                weights=(trunk[data['JOINTS_0']]*data['WEIGHTS_0']).sum(1)
                if 'JOINTS_1' in data: weights+=(trunk[data['JOINTS_1']]*data['WEIGHTS_1']).sum(1)
                return ((normal[:,2]>.22)&(weights[geo].mean(1)>.38)&(t[:,:,2].min(1)<.021)&(t[:,:,2].max(1)>-.021)&
                        (t[:,:,:2].min(1)<.025).all(1)&(t[:,:,:2].max(1)>-.025).all(1))
            lc=np.flatnonzero(panel(a,lt,f)); hc=np.flatnonzero(panel(high,ht,faces))
            def project(x,polys,choices):
                tr=polys[choices]; ab=tr[:,1,:2]-tr[:,0,:2]; ac=tr[:,2,:2]-tr[:,0,:2]; p=x-tr[:,0,:2]
                cross=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0]
                den=cross(ab,ac);u=cross(p,ac)/den;v=cross(ab,p)/den; w=np.stack([1-u-v,u,v],axis=1)
                z=(tr[:,:,2]*w).sum(1)
                valid=(w.min(1)>-1e-5)&(abs(z)<.022)
                if not valid.any(): return None
                best=np.argmin(np.where(valid,abs(z),np.inf));return choices[best],w[best]
            locations=[np.zeros(2)]
            for r,count in [(.012,7),(.024,8)]:
                locations.extend(r*np.stack([np.cos(np.arange(count)*2*np.pi/count),np.sin(np.arange(count)*2*np.pi/count)],axis=1))
            # Split the existing edges through the seat too, preserving shared boundaries while the plate moves.
            for face in lc:
                tr=lt[face]
                for i in range(3):
                    v0=tr[i,:2]; edge=tr[(i+1)%3,:2]-v0
                    t=-v0@edge/max(edge@edge,1e-20)
                    for ds in (-.014,0,.014):
                        u=t+ds/max(1e-8,np.linalg.norm(edge))
                        if .002<u<.998 and np.linalg.norm(v0+edge*u)<.026: locations.append(v0+edge*u)
            locations=np.unique(np.round(locations,7),axis=0)
            by_face={}; additions={k:[] for k in a}
            def attributes(ix,weights,ref,hw):
                target=faces[ref]; p=hw@high['POSITION'][target]
                merged=np.zeros(len(names))
                for j,wj in zip(target,hw): np.add.at(merged,high['JOINTS_0'][j],wj*high['WEIGHTS_0'][j])
                q=coords(p);radius=np.linalg.norm(q[:2]); blend=np.clip((.026-radius)/.007,0,1)
                blend=blend*blend*(3-2*blend)
                # A cut on a rigid shaft must track the local panel normal even as its parent triangle shears.
                # Match the actual plate plane and its baked frame on the contact disc; blend out at its edge.
                merged*=1-blend;merged[socket]+=blend
                p-=blend*q[2]*n
                joints=np.argsort(merged)[-4:][::-1]; weights4=merged[joints]; weights4/=weights4.sum()
                attrs={k:weights@v[ix] for k,v in a.items()}
                attrs.update(POSITION=p, NORMAL=unit(hw@high['NORMAL'][target]),JOINTS_0=joints,WEIGHTS_0=weights4)
                if 'JOINTS_1' in attrs: attrs.update(JOINTS_1=np.zeros(4),WEIGHTS_1=np.zeros(4))
                return attrs
            for xy in locations:
                hr=project(xy,ht,hc); lr=project(xy,lt,lc)
                if hr is None or lr is None: continue
                i,w=lr
                # Both triangles that own an edge must receive its new position.
                for j in (lc if w.min()<.0001 else [i]):
                    r=project(xy,lt,[j])
                    if r is None: continue
                    _,weights=r
                    if weights.max()>.99999: continue
                    idx=len(low)+len(additions['POSITION'])
                    data=attributes(f[j],weights,*hr)
                    for key,v in data.items(): additions[key].append(v)
                    by_face.setdefault(j,[]).append((idx,weights[1:]))
                    protected.add(idx)
            # Original vertices already inside the sampled disc must follow the same piece of armour.
            for i in np.unique(f[lc]):
                if np.linalg.norm(low[i,:2])<.020 and abs(low[i,2])<.015:
                    hr=project(low[i,:2],ht,hc)
                    if hr is None: continue
                    data=attributes([i],np.ones(1),*hr)
                    for key,v in data.items():a[key][i]=v
                    protected.add(i)
            new_faces=[]
            for j,ids in enumerate(f):
                if j not in by_face: new_faces.append(ids);continue
                points=by_face[j]; uv=np.vstack([np.eye(3)[:,1:],[w for _,w in points]])
                uniq,idx=np.unique(uv.round(6),axis=0,return_index=True)
                vi=np.array([*ids,*[i for i,w in points]])[idx]
                for t in Delaunay(uniq).simplices:
                    p=uniq[t];u=p[1]-p[0];v=p[2]-p[0]
                    if u[0]*v[1]-u[1]*v[0]>1e-7:new_faces.append(vi[t])
            a={k:np.vstack([v,np.asarray(additions[k],dtype=v.dtype)]) if additions[k] else v for k,v in a.items()}
            f=np.asarray(new_faces)
        # Recover the far LOD budget outside hand, sole and mount surfaces.
        lock=np.zeros(len(a['POSITION']),bool);lock[list(protected)]=1
        ns=names[a['JOINTS_0'][np.arange(len(lock)),a['WEIGHTS_0'].argmax(1)]]
        for side in 'LR':
            foot=(np.isin(names[a['JOINTS_0']],[f'Bip01 {side} Foot',f'Bip01 {side} Toe0'])*a['WEIGHTS_0']).sum(1)>.3
            y=a['POSITION'][:,1];lock|=foot&(y<=y[foot].min()+.006)
        lock|=np.array([n.startswith('Bip01 R ') and n.split()[-1].startswith(('Hand','Thumb','Index','Middle','Ring','Pinky','Finger')) for n in ns])
        if level==3: lock|=limb_extrema(a,names)
        f=simplify(a,f,[0,4490,2040,817][level],lock)
        put(g,meshes[level],a,f);put(g,meshes[level+4],a,f)
        print('plate fit',level,len(f),len(protected),flush=True)
