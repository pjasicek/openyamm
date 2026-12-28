"""Pair every directed edge by bind point and weights. Check the pairing after deformation too."""
from studio import *
import json
records=[]
for level in range(8):
    for source in (g,bill):
        fs=[];key=[];nv=0
        for src,m,a,f in data(level):
            if src!=source:continue
            attributes=[a[k] for k in ('POSITION','JOINTS_0','WEIGHTS_0') if k in a]
            key.append(np.hstack(attributes))
            fs.append(f+nv)
            nv+=len(key[-1])
            if src==g:
                maps=m['extensions']['KHR_materials_variants']['mappings']
                assert [p['variants'] for p in maps]==[[i] for i in range(9)]
                materials=[src.j['materials'][p['material']] for p in maps]
                for i,mat in enumerate(materials):
                    r=json.loads((P/'textures/7m452_ramps.json').read_text())[i]
                    assert mat['name'].endswith(r['skin']) and mat['extras']['openyamm_region_ramps']==r['ramps']
                    assert mat['pbrMetallicRoughness']==materials[0]['pbrMetallicRoughness']
                    assert mat['extras']['openyamm_region_mask']==materials[0]['extras']['openyamm_region_mask']
        f=np.vstack(fs)
        _,ix,ind=np.unique(np.vstack(key),axis=0,return_index=True,return_inverse=True)
        a=ind.ravel()[f]
        edges=np.vstack([a[:,[i,(i+1)%3]] for i in range(3)])
        assert np.array_equal(np.sort(edges[:,0]*nv+edges[:,1]),np.sort(edges[:,1]*nv+edges[:,0]))
        frames=0
        maxgap=0
        minarea=1.
        for clip in body.clips:
            for k in range(len(world(clip)['Sword'])):
                posed=np.vstack([v for src,m,b,t,v,n in frame(clip,k,level) if src==source])
                maxgap=max(maxgap,np.max(abs(posed-posed[ix[ind.ravel()]])))
                p=posed[f]
                minarea=min(minarea,.5*np.min(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)))
                frames+=1
        assert frames==414 and maxgap<1e-8 and minarea>0
        records.append(dict(name=source.j['meshes'][level]['name'],tris=len(f),keys=frames,unpaired=0,max_gap_m=float(maxgap),min_triangle_mm2=float(minarea*1e6)))
        print(records[-1],flush=True)
(O/'checks/sealed.json').write_text(json.dumps(records,indent=2))
