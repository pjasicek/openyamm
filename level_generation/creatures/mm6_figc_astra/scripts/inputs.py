"""Measure the deployed skeleton and equipment in Blender coordinates, in millimetres."""
import hashlib
import sys, json, shutil, struct
from pathlib import Path
import numpy as np


P=Path(__file__).resolve().parents[1]
root=P.parents[2]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
src=root/'assets_source/worlds/mm6/models'
def geometry(model,pose):
    pts=[]; faces=[]; n=0
    for v,f in model.skinned_positions(pose):
        pts.extend(v)
        faces.extend(f+n)
        n+=len(v)
    return np.array(pts)@rot.T*1000,np.array(faces)

rot=np.array([[1,0,0],[0,0,-1],[0,1,0]])
out={}
info={}
for name in ['figc','gua','pfem']:
    path=work/'before_install/mm6_figc.glb' if name=='figc' else src/f'mm6_{name}.glb'
    actor=Model(Glb(path))
    world=actor.world(actor.sample('Standing',0))
    v,f=geometry(actor,world)
    out[name]=v
    out[name+'_f']=f
    print(name,len(f),v.min(0),v.max(0))
    if name!='figc':continue
    nodes=actor.glb.json['nodes']
    joint={nodes[i]['name']:i for i in actor.joints}
    info['clips_s']={k:actor.clip_times(k)[-1] for k in actor.clips}
    info['joints']={k:dict(parent=nodes[actor.parent[i]].get('name'),
        bind_mm=(rot@actor.world({})[i,:3,3]*1000).tolist(),
        standing_mm=(rot@world[i,:3,3]*1000).tolist()) for k,i in joint.items()}
    # The crown is at centre, well within the lateral sockets.
    heights=[]
    for time in actor.clip_times("Standing"):
        pose=actor.world(actor.sample("Standing",time))
        skin,_=geometry(actor,pose)
        axis=(rot@pose[joint["B_Head"],:3,3])*1000
        dome=skin[abs(skin[:,0]-axis[0])<50,2].max()
        heights.append([skin[:,2].min(),dome,dome-skin[:,2].min()])
    info['sole_crown_height_mm']=heights[0]
    info['height_range_mm']=np.ptp(heights,axis=0).tolist()
    print('Standing',heights[0],np.min(heights,0),np.max(heights,0),len(joint))
    for key in ('Axe','Shield'):
        file=work/f'mm6_figc_{key.lower()}.glb'
        shutil.copyfile(src/file.name,file)
        m=Model(Glb(file))
        x,t=geometry(m,m.world({}))
        out[key]=x
        out[key+'_f']=t
        socket=world[joint[key]]
        out[key+'_old']=x@(rot@socket[:3,:3]@rot.T).T+rot@socket[:3,3]*1000
        if key=='Shield':
            # Six edges of the decimated handle span the mid-plane. Work from both end rings.
            edges=np.vstack([t[:,[i,i-2]] for i in range(3)])
            a,b=x[edges].transpose(1,0,2)
            spans=(a[:,2]*b[:,2]<0)&(np.maximum(np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1))<100)
            grips=np.unique(x[np.unique(edges[spans])].round(3),axis=0)
            ends=np.array([grips[grips[:,2]*s>0].mean(0) for s in (-1,1)])
            axis=ends[1]-ends[0]
            axis/=np.linalg.norm(axis)
            origin=ends.mean(0)
            from scipy.optimize import least_squares
            def line(params):
                u=np.r_[params[2:],1]
                return np.r_[params[:2],0],u/np.linalg.norm(u)
            def residual(params):
                c,u=line(params)
                return np.linalg.norm(np.cross(grips-c,u),axis=1)-11
            origin,axis=line(least_squares(residual,np.r_[origin[:2],axis[:2]/axis[2]]).x)
            print(grips)
        else:
            grips=x[np.isclose(x[:,2],-85)]
            origin=np.zeros(3)
            axis=np.array([0.,0.,1.])
        radii=np.linalg.norm(np.cross(grips-origin,axis),axis=1)
        print(key,origin,axis,radii.min(),radii.max())
        out[key+'_origin']=origin
        out[key+'_axis']=axis
        info[key]=dict(grip_origin_mm=origin.tolist(),grip_axis=axis.tolist(),
            radius_range_mm=[float(radii.min()),float(radii.max())],sha256=hashlib.sha256(file.read_bytes()).hexdigest(),triangles=len(t),
            joint_world_gltf=socket.tolist(),joint_hand_gltf=(np.linalg.inv(world[actor.parent[joint[key]]])@socket).tolist())
np.savez(work/'reference.npz',**out)
table=(root/'assets_dev/worlds/mm6/_legacy/bin_tables/dsft.bin').read_bytes().lower()
pal={table[i:i+12].split(b'\0')[0].decode():struct.unpack_from('<h',table,i+50)[0]
     for i in range(8,len(table)-60,60) if table[i+12:i+20]==b'figcsta\0'}
assert list(pal.values())==[212,211,210]
info['palettes']=pal
(work/'inputs.json').write_text(json.dumps(info,indent=2))
