"""Reopen the collapsed front/back leather and split pinched mantle fans without dropping any face."""
from common import *
from merge_head_material import compact,append_accessor
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
work=ROOT/'work/correction1';source=work/'motion.glb'
rig=gg.Glb(source);g=Glb(source);cfg=json.loads((ROOT/'gates.json').read_text())
savepath=work/'seams.glb';report={}
for mi,m in enumerate(gg.load_meshes(rig)):
    if mi%4 not in (2,3):continue
    pr=g.json['meshes'][mi]['primitives'][0];attrs=pr['attributes'];arrays={k:g.accessor(v) for k,v in attrs.items()}
    fid=m.faces.copy();extra=[];delta=[];log={}
    for name in ('loincloth','mantle'):
        target=m.select(cfg['regions'][name]);ix=np.flatnonzero(target[m.faces].all(1))
        faces=m.weld[m.faces[ix]];edges={}
        for i,tri in enumerate(faces):
            for a,b in zip(tri,np.roll(tri,-1)):edges.setdefault(tuple(sorted((a,b))),[]).append(i)
        over={v for edge,ls in edges.items() if len(ls)>2 for v in edge}
        boundary=[k for k,ls in edges.items() if len(ls)==1]
        bad=over|{k for k in set(v for e in boundary for v in e) if sum(k in e for e in boundary)>2}
        if name=='loincloth' and over:
            # Give the two collapsed leather sides a physical 0.8 mm separation, including their pinched tip.
            for f in faces:
                if set(f)&over and any(np.array_equal(np.sort(f),np.sort(v)) and not np.array_equal(f,v) for v in faces):
                    bad.update(f)
        shifts=0
        for v in sorted(bad):
            touch=np.flatnonzero((faces==v).any(1));groups=[]
            if name=='loincloth':
                tris=m.vertices[m.faces[ix[touch]]];norm=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
                groups=[touch[norm[:,2]<0],touch[norm[:,2]>=0]]
            else:
                pending=set(touch)
                while pending:
                    st=[pending.pop()]
                    for face in st:
                        for vv in faces[face]:
                            if vv==v:continue
                            linked=set(edges[tuple(sorted((v,vv)))]) & pending
                            st.extend(linked);pending-=linked
                    groups.append(np.array(st))
            for j,group in enumerate(groups):
                if not len(group) or (name=='mantle' and j==0):continue
                patch=ix[group];t=m.vertices[m.faces[patch]]
                shift=(np.array([0,0,(j-.5)*.0008]) if name=='loincloth' else .00045*unit(t.reshape(-1,3).mean(0)-m.vertices[m.weld_first[v]]))
                for original in np.unique(m.faces[patch][m.weld[m.faces[patch]]==v]):
                    use=m.faces[patch]==original
                    new=len(m.vertices)+len(extra);extra.append(original);delta.append(shift)
                    a,b=np.where(use);fid[patch[a],b]=new;shifts+=1
        log[name]=dict(split_copies=shifts,previous_faces=len(ix))
    if extra:
        for k,old in arrays.items():
            copy=old[extra].copy()
            if k=='POSITION':copy+=np.array(delta)
            values=np.concatenate((old,copy));src=g.json['accessors'][attrs[k]]
            attrs[k]=append_accessor(g.json,g.bin,values.astype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[src['componentType']]),src,34962)
        src=g.json['accessors'][pr['indices']]
        pr['indices']=append_accessor(g.json,g.bin,fid.ravel().astype({5123:'<u2',5125:'<u4'}[src['componentType']]),src,34963)
    report[mi]=log
g.json,g.bin=compact(g.json,g.bin);g.write(savepath)
r=gg.Glb(savepath);lodregions={}
for mi,m in enumerate(gg.load_meshes(r)):
    if mi not in report:continue
    old=gg.load_meshes(rig)[mi]
    for name in ['mantle','loincloth']:
        sel=old.select(cfg['regions'][name]);wanted=sel[old.faces].all(1)
        if name=='mantle':
            m.find_components();labels=np.unique(m.components[m.faces[wanted]].ravel())
            seeds=[m.rest[np.flatnonzero(m.components==l)[0]].tolist() for l in labels]
            spec={'component_seeds':seeds};lodregions.setdefault(m.label.split('/')[-1],{})[name]=spec
        else:spec=cfg['regions'][name]
        mask=m.select(spec);assert np.array_equal(wanted,mask[m.faces].all(1))
        try:surface=gg.Surface(m,mask,cap=True)
        except ValueError as ex:report[mi][name]['cap']=str(ex)
        else:report[mi][name]['cap']=len(surface.loops)
save(work/'seams.json',report);save(work/'cloth-regions.json',lodregions)
