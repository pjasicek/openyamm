"""Measure the skinned wing fan and its connection to the moving torso independently of biped audit labels."""
from common import *
from surface import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
from scipy.spatial import cKDTree
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def angle(a,b):return np.rad2deg(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
def distance(q,faces):
    tr=cKDTree(faces.mean(axis=1)).query(q,k=18)[1];near=faces[tr].reshape(-1,3,3)
    p,_=closest_on_triangles(np.repeat(q,18,axis=0),*near.transpose(1,0,2))
    return np.linalg.norm(q[:,None]-p.reshape(-1,18,3),axis=2).min(1)
records={}
for version,source in [('before',OLD),('after',OUT)]:
    m=Model(Glb(source));a=surfaces(m)[0]
    names=[n['name'] for n in m.glb.json['nodes']]
    p,vid,rev=np.unique(a.xyz.round(6),axis=0,return_index=True,return_inverse=True)
    tr=rev[a.tri];e=np.vstack([tr[:,[0,1]],tr[:,[1,2]]])
    _,lab=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(p),len(p))),directed=False)
    groups=sorted(np.unique(lab),key=lambda l:-np.count_nonzero(lab==l))
    body=a.tri[lab[tr[:,0]]==groups[0]]
    orig=body[abs(a.xyz[body].mean(1)[:,0])<.17]
    sides={}
    for group in groups[1:3]:
        wing=vid[lab==group];inner=wing[abs(a.xyz[wing,0])<.18]
        gap=distance(a.xyz[inner],a.xyz[orig]);root=inner[np.argsort(gap)[:min(12,len(inner))]]
        sign=np.sign(a.xyz[wing,0].mean());side='L' if sign>0 else 'R'
        ix=wing[np.argmax(sign*a.xyz[wing,0])]
        sides[side]=(wing,root,ix)
    results={}
    for clip in m.clips:
        rows={}
        end=m.clip_times(clip)[-1]
        for t in np.linspace(0,end,round(end*72)+1):
            w=m.world(m.sample(clip,t));q=a.skin(w[m.joints]@m.inverse_binds)
            for s,(wing,root,tip) in sides.items():
                def jt(n):return w[names.index(n+'_'+s),:3,3]
                arm,elbow,wrist=jt('UpperArm'),jt('ForeArm'),jt('Finger1a')
                ray1,ray3=jt('Finger1b')-wrist,jt('Finger3b')-wrist
                # Measure the sheet's depth about its fitted plane, including bank, without treating roll as camber.
                points=q[wing];_,_,dirs=np.linalg.svd(points-points.mean(0),full_matrices=False)
                heights=(points-points.mean(0))@dirs[-1]
                gap=distance(q[root],q[orig])
                r={'elbow_deg':angle(arm-elbow,wrist-elbow),'finger_spread_deg':angle(ray1,ray3),'wrist_height':wrist[1],
                   'tip_height':q[tip,1],'sheet_camber_p95_minus_p05_mm':np.ptp(np.percentile(heights,[5,95]))*1000,
                   'root_surface_nearest_mm':gap.min()*1000,'root_surface_median_mm':np.median(gap)*1000}
                for k,v in r.items():rows.setdefault(s+'_'+k,[]).append(v)
        results[clip]={k:[float(min(v)),float(max(v))] for k,v in rows.items()}
    records[version]=results
native=P.parent/'mm6_bat/native';frames=[]
for i,l in enumerate('abcdef'):
    im=Image.open(native/f'batwa{l}0.png')
    frames.append(dict(frame=f'batwa{l}0',t=i*.125,opaque_bbox=im.getchannel('A').getbbox()))
save(P/'review/wing-contract.json',dict(native_cycle_s=.75,native_frames=frames,bat=records))
