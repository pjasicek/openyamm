"""Identify which physical pieces contribute to the stock signed forearm depth."""
import json,runpy
from common import *
from scipy.spatial import cKDTree
gates=P/'review/gates'
sys.argv=['arm_hand_gate.py',str(OUT),str(P/'work/arm-definition.json'),'--side','L= L ','--side','R= R ','--outer-only','--exact','--clips','definitions']
sys.path.insert(0,str(P.parent/'mm9_peasantm1_claude/scripts'))
gate=runpy.run_path(str(P.parent/'mm9_peasantm1_claude/scripts/arm_hand_gate.py'),run_name='__main__')
m=gate['model'];lab=shells(m.primitives[0]);tri=gate['tris']
report=json.loads((gates/'arms.json').read_text())
out={}
for clip,row in report['clips'].items():
    for side,stat in row.items():
        if not stat['forearm_in_body_cm']:continue
        d=gate['SID'][side];w,pts=gate['posed'](clip,stat['forearm_frame48']/48)
        vi=d['fv'];fi=d['body_f'];f=tri[fi]
        depth=gate['exact_depth'](pts[vi],pts,fi)
        worst=int(depth.argmax());pt=pts[vi[worst]]
        t=pts[f];near=cKDTree(t.mean(1)).query(pt,k=min(40,len(f)))[1]
        a,b,c=t[near].transpose(1,0,2)
        q,_=gate['closest_on_triangles'](np.tile(pt,(len(near),1)),a,b,c)
        nearest=near[np.argmin(np.linalg.norm(q-pt,axis=1))]
        physical=tri[lab[tri[:,0]]==lab[f[nearest,0]]]
        va,vb,vc=(pts[physical]-pt).transpose(1,0,2)
        lengths=np.linalg.norm(pts[physical]-pt,axis=2)
        det=np.einsum('ij,ij->i',va,np.cross(vb,vc))
        den=lengths.prod(1)+np.einsum('ij,ij->i',va,vb)*lengths[:,2]+np.einsum('ij,ij->i',vb,vc)*lengths[:,0]+np.einsum('ij,ij->i',vc,va)*lengths[:,1]
        wn=abs(np.arctan2(det,den).sum()/(2*np.pi))
        whole_q,_=gate['closest_on_triangles'](np.tile(pt,(len(physical),1)),*pts[physical].transpose(1,0,2))
        separation=float(np.min(np.linalg.norm(whole_q-pt,axis=1)))
        assert wn<.5 and separation>.001, (clip,side,wn,separation)
        out[clip+' '+side]=dict(physical_gap_mm=round(separation*1000,2),absolute_winding=round(wn,5),depth_mm=round(1000*float(depth[worst]),2),probe_shell=int(lab[vi[worst]]),
            nearest_shell=int(lab[f[nearest,0]]),probe_rest=m.primitives[0]['positions'][vi[worst]].round(4).tolist(),
            nearest_rest=m.primitives[0]['positions'][f[nearest]].mean(0).round(4).tolist())
print(json.dumps(out,indent=2))
(gates/'arm-surfaces.json').write_text(json.dumps(out,indent=2))
