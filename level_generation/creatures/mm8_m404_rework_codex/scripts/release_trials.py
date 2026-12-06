"""Choose reachable withdrawal timings on the posed near and coarse surfaces before the independent signed audit."""
from common import *
from scipy.ndimage import map_coordinates
import subprocess,os
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
work=ROOT/'work/correction1';fields=[np.load(work/f'field{l}.npz')['field'][...,0].copy() for l in range(4)]
field=np.load(work/'field0.npz');step=float(field['step']);origin=field['origin'];results={}
def build(left,right):
    subprocess.run([sys.executable,ROOT/'scripts/unhook.py'],env={**os.environ,'A9_RELEASE_L':str(left),'A9_RELEASE_R':str(right)},check=True)
if len(sys.argv)>1 and sys.argv[1]=='selected':
    choice=json.loads((work/'release-choice.json').read_text())['durations_s'];build(*choice);sys.exit()
for left,right in [(.031,.020),(.038,.024),(.045,.029),(.052,.034),(.060,.040)]:
    build(left,right);rig=gg.Glb(work/'unhook.glb');a=next(v for v in rig.doc['animations'] if v['name']=='Death')
    for s,start,end,dur in [('L',.10,.236,left),('R',.35,.456,right)]:
        t=np.linspace(start,end,151);w=rig.pose(a,t);rel=(gg.C@np.linalg.inv(w[:,rig.names['Socket_Sword']]))[:,None]@w
        bylod=[]
        for mi,m in enumerate(gg.load_meshes(rig)):
            mask=m.weight([f'B_{s}_Hand',f'B_{s}_Finger*'])>=.3;tri=m.faces[mask[m.faces].all(1)]
            vi,ix=np.unique(tri,return_inverse=True);ix=ix.reshape(-1,3)
            v=np.c_[m.vertices[vi],np.ones(len(vi))];base=np.einsum('nkij,nj->nki',m.bind[m.joints[vi]],v)*m.weights[vi,:,None]
            bary=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3])
            worst=0.;at=0.
            for tt,pose in zip(t,rel):
                p=np.einsum('vkij,vkj->vi',pose[m.skin_nodes[m.joints[vi]],:3],base)
                pts=np.einsum('bc,fcj->fbj',bary,p[ix]).reshape(-1,3)
                ok=(abs(pts[:,0])<.120)&(abs(pts[:,1])<.075)&(pts[:,2]>-.198)&(pts[:,2]<.232)
                if ok.any():
                    sd=map_coordinates(fields[mi%4],((pts[ok]-origin)/step).T,order=1,mode='nearest',prefilter=False)
                    if -sd.min()>worst:worst=float(-sd.min());at=float(tt)
            bylod.append([worst*1000,at])
        results.setdefault(s,{})[dur]=bylod
    print(left,right,[(s,max(v[0] for v in results[s][dd])) for s,dd in [('L',left),('R',right)]],flush=True)
choice=[min(results[s],key=lambda d:max(e[0] for e in results[s][d])+.35*results[s][d][0][0]) for s in 'LR']
build(*choice);save(work/'release-choice.json',dict(durations_s=choice,exact_skin_interpolated_field=results))
