from common import *
from merge_head_material import compact
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
rig=gg.Glb(EXPORT);n=rig.names['B_Neck'];anim=next(v for v in rig.doc['animations'] if v['name']=='Hit')
angle=json.loads((ROOT/'review/recoil.json').read_text())['degrees']
def weight(t):return np.sin(np.pi*np.clip(t/.12,0,1))**2
g=Glb(EXPORT);m=Model(g);a=next(v for v in g.json['animations'] if v['name']=='Hit')
c=next(c for c in a['channels'] if c['target']==dict(node=n,path='rotation'));s=a['samplers'][c['sampler']]
# Include original keys and sample the short correction at 240 Hz, preserving key values outside it.
tt=np.unique(np.r_[g.accessor(s['input']).ravel(),np.linspace(0,.12,31)]).astype('float32');tt=np.unique(tt)
ww=np.linalg.inv(gg.C)@rig.pose(anim,tt);p=m.parent[n]
parent=R.from_matrix(ww[:,p,:3,:3]);world=R.from_matrix(ww[:,n,:3,:3])
turn=R.from_euler('y',angle*weight(tt),degrees=True);q=(parent.inv()*turn*world).as_quat()
s.update(input=g.append_accessor(tt,'SCALAR'),output=g.append_accessor(q,'VEC4'))
g.json,g.bin=compact(g.json,g.bin);g.write(ROOT/'work/recoil.glb')
