"""Exact triangle overlaps supplement the capped-cloth gate on open coarse surfaces. Full cycles, all keys and seam."""
from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
cfg=json.loads((p/'gates.json').read_text())
sword=gg.Glb(p/'work/before_rework/mm8_m404_sword.glb');sm=gg.load_meshes(sword)
def section(mesh,mask,omit=None):
    sel=mask[mesh.faces].all(1)
    if omit is not None:sel&=~omit[mesh.faces].any(1)
    faces=mesh.faces[sel];ix,inv=np.unique(faces,return_inverse=True)
    return ix,inv.reshape(-1,3).tolist()
def make(points,groups):
    res={}
    for name,(ix,faces) in groups.items():
        v=points[ix]
        if len(v):res[name]=[v,faces,v.min(0),v.max(0),None]
    return res
def count(a,b):
    if (a[2]>b[3]).any() or (b[2]>a[3]).any():return 0
    for s in (a,b):
        if s[4] is None:s[4]=BVHTree.FromPolygons(s[0].tolist(),s[1],all_triangles=True)
    return len(a[4].overlap(b[4]))
for side in sys.argv[sys.argv.index('--')+1:]:
    root=p/('work/before_rework' if side=='before' else 'export')
    g=gg.Glb(root/'mm8_m404.glb');report={}
    for level,mesh in enumerate(gg.load_meshes(g)[:4]):
        # Colour and shadow are audited separately by the shared gate. Only visible geometry makes contact.
        assert 'colour' in mesh.label
        region=cfg['regions']['mantle']
        if side=='after' and (p/'work/correction1/cloth-regions.json').exists():
            region=json.loads((p/'work/correction1/cloth-regions.json').read_text()).get(mesh.label.split('/')[-1],{}).get('mantle',region)
        mantle=mesh.select(region);apron=mesh.select(cfg['regions']['loincloth'])
        weights=lambda patterns:mesh.weight(patterns)>.5
        limbs=weights(['B_*_UpperArm*','B_*_Forearm*','B_*_Hand','B_*_Finger*'])
        # Select the actual crest tips above the eyes; the jaw is continuous with the head on both revisions.
        head=weights(['B_Head','Jaw','B_Neck','Neck*'])
        target={'mantle':section(mesh,mantle),'apron':section(mesh,apron),'arms':section(mesh,limbs, mantle),
                'knees':section(mesh,weights(['B_*_Thigh','B_*_Calf','*_HorseLink']),apron),
                'chest':section(mesh,weights(['B_Spine*','B_Pelvis']),mantle|apron),
                'head':section(mesh,head),'crest':section(mesh,head&(mesh.rest[:,2]>1.78)),
                'tail':section(mesh,weights(['Tail*']))}
        target['forearms']=section(mesh,weights(['B_*_Forearm*']),mantle)
        target['upperarms']=section(mesh,weights(['B_*_UpperArm*']),mantle)
        target['distal_arms']=section(mesh,weights(['B_*_Forearm*','B_*_Hand','B_*_Finger*']),mantle)
        target['shoulders']=section(mesh,weights(['B_*_UpperArm*','B_*_Clavicle'])&(mesh.rest[:,2]>1.31),mantle)
        target['shins']=section(mesh,weights(['B_*_Calf','*_HorseLink'])&(mesh.rest[:,2]<.57),apron)
        target['jaw']=section(mesh,(mesh.weight(['Jaw'])>.25) if 'Jaw' in g.names else head&(mesh.rest[:,2]<1.70))
        target['knee_band']=section(mesh,weights(['B_*_Thigh','B_*_Calf','*_HorseLink'])&(mesh.rest[:,2]>.5)&(mesh.rest[:,2]<.7),apron)
        for s in 'LR':target[s+'hand']=section(mesh,weights([f'B_{s}_Hand',f'B_{s}_Finger*']))
        sw=sm[level];h=sw.rest[:,2]
        sword_parts={'blade':section(sw,h>.25),'guard':section(sw,(h>.10)&(h<.31)),
                     'hilt':section(sw,h<.151)}
        checks=[('mantle','arms'),('mantle','upperarms'),('mantle','forearms'),('mantle','distal_arms'),('apron','knees'),('apron','knee_band')]+[(a,b) for a in ('blade','guard') for b in ('apron','mantle','knees','head','crest','chest','tail','Lhand','Rhand','shoulders','shins','jaw','forearms','upperarms')]+[('hilt','Lhand'),('hilt','Rhand')]
        for name,anim,start,end in g.clips():
            keys=np.unique(np.concatenate([g.accessor(s['input']).ravel() for s in anim['samplers']])).astype(float)
            times=np.unique(np.r_[keys,(keys[:-1]+keys[1:])*.5,np.linspace(start,end,481)])
            poses=g.pose(anim,times);sweeps={};ii=g.names['Socket_Sword']
            for t,pose in zip(times,poses):
                pts=mesh.posed(pose);body=make(pts,target)
                # mesh.rest is Z-up, attachment-node coordinates use the file's Y-up frame.
                pp=gg.transform(pose[ii]@np.linalg.inv(gg.C),sw.rest)
                body.update(make(pp,sword_parts))
                for a,b in checks:
                    if a not in body or b not in body:continue
                    hits=count(body[a],body[b])
                    if not hits:continue
                    k=a+'_'+b
                    if k not in sweeps:sweeps[k]=dict(first=float(t),last=float(t),samples=0,peak_pairs=0)
                    d=sweeps[k];d['last']=float(t);d['samples']+=1
                    if hits>d['peak_pairs']:d.update(peak_pairs=hits,peak_time=float(t))
            report.setdefault(name,[]).append(dict(lod=level,samples=len(times),triangles={k:len(v[1]) for k,v in (target|sword_parts).items()},overlap=sweeps))
        (p/'review'/side/'triangles.json').write_text(json.dumps(report,indent=2))
        print(side,level,flush=True)
