"""Measure region excess on each distinct actual color and shadow surface with the shared audit's thresholds."""
from common import *
import hashlib,tempfile
from motion_audit import Audit,REGIONS,STRETCH,SQUASH
report={}
for case,src in [('before',oldpath),('revised',P/'export/mm7_m372.glb'),('desktop',P/'work/runtime_root/worlds/mm7/models/mm7_m372.glb')]:
    g=Glb(src);res=report[case]={};cache={}
    for i,mesh in enumerate(g.j['meshes']):
        surf=hashlib.sha256()
        for pr in mesh['primitives']:
            for key in ('POSITION','JOINTS_0','WEIGHTS_0'):
                surf.update(g.acc(pr['attributes'][key]).tobytes())
            surf.update(g.acc(pr['indices']).tobytes())
        key=surf.hexdigest();name=mesh['name']
        if key in cache:
            res[name]=dict(same_skinned_geometry=cache[key]);continue
        cache[key]=name
        node=next(n for n in g.j['nodes'] if 'mesh' in n);node['mesh']=i;node['name']='Measured'
        mesh['name']='Measured';f=P/'work/tmp/probe-m372.glb';g.save(f);a=Audit(f);f.unlink();mesh['name']=name
        totals=np.bincount(a.tri_region[a.valid],a.rest_area[a.valid],len(REGIONS));use=totals>.002*totals.sum();clips={};floors={}
        for clip in a.model.clips:
            t=max(a.model.clip_times(clip));peak=np.zeros(len(REGIONS));times=np.linspace(0,t,max(2,round(t*30)+1))
            low=[]
            for v in times:
                posed,scale,palette,_=a.pose(clip,v);hi,lo,fold,live=a.deformation(posed,scale,palette)
                low.append(posed[:,1].min())
                bad=live&((hi>STRETCH)|(lo<SQUASH)|fold)
                peak=np.maximum(peak,100*np.bincount(a.tri_region[bad],a.rest_area[bad],len(REGIONS))/np.maximum(totals,1e-20))
            floors[clip]=[round(float(np.min(low))*1000,3),round(float(np.max(low))*1000,3)]
            clips[clip]={k:round(float(v),2) for k,v,u in zip(REGIONS,peak,use) if u}
        res[name]=dict(surface_hash=key,bad_pct=clips,floor_mm=floors,excess_pp={k:{r:round(v-clips['Standing'][r],2) for r,v in vs.items()} for k,vs in clips.items()})
        print(case,name,flush=True)
    (P/'review/gates/all-levels.json').write_text(json.dumps(report,indent=1))
