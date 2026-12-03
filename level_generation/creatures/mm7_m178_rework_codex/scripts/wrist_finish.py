from common import *
from merge_head_material import compact
g=Glb(ROOT/'work/polish-input.glb');fix=json.loads((ROOT/'review/wrist-repair.json').read_text())
j=next(i for i,n in enumerate(g.json['nodes']) if n['name']=='B_R_Hand');a=next(v for v in g.json['animations'] if v['name']=='Attack')
s=a['samplers'][next(c['sampler'] for c in a['channels'] if c['target']==dict(node=j,path='rotation'))]
t=g.accessor(s['input']).ravel();old=R.from_quat(g.accessor(s['output']))
def smooth(k):
    x=np.clip(k,0,1);return x*x*(3-2*x)
gain=smooth((t-fix['start'])/fix['rise'])*(1-smooth((t-fix['end'])/fix['fall']))
v=(old*R.from_rotvec(np.radians(gain*fix['degrees'])[:,None]*fix['local_axis'])).as_quat()
s['output']=g.append_accessor(v,'VEC4');g.json,g.bin=compact(g.json,g.bin)
out=Path(sys.argv[1]) if len(sys.argv)>1 else EXPORT
temp=out.with_suffix('.tmp');g.write(temp);temp.replace(out)
