"""Bake the measured release and garment paths over the prior h16 and fall fit."""
from common import *
from scipy.interpolate import PchipInterpolator
from merge_head_material import compact
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
work=ROOT/'work/correction1';src=work/'seams.glb';g=Glb(src);rig=gg.Glb(src)
rp=json.loads((work/'release-path.json').read_text());ap=json.loads((work/'apron-path.json').read_text())
for name,a,st,en in rig.clips():
    if name not in ('Jog','Death'):continue
    srcanim=next(v for v in g.json['animations'] if v['name']==name)
    spec=ap[name];keys=np.unique(np.concatenate([rig.accessor(s['input']).ravel() for s in a['samplers']]))
    t=np.unique(np.r_[keys,spec['times'],np.linspace(st,en,round(en*240)+1),rp['times'] if name=='Death' else []].astype('f'))
    w=rig.pose(a,t);pel=rig.names['B_Pelvis']
    def settrack(i,path,values):
        target=dict(node=i,path=path)
        out=g.append_accessor(values,'VEC4' if path=='rotation' else 'VEC3');inp=g.append_accessor(t,'SCALAR')
        sampler=dict(input=inp,output=out,interpolation='LINEAR');ch=next((v for v in srcanim['channels'] if v['target']==target),None)
        if ch:srcanim['samplers'][ch['sampler']]=sampler
        else:srcanim['channels'].append(dict(target=target,sampler=len(srcanim['samplers'])));srcanim['samplers'].append(sampler)
    i=rig.names['B_Loincloth'];axis=unit((w[:,pel]@np.linalg.inv(rig.rest[pel]))[:,:3,0])
    turn=R.from_rotvec(axis*np.deg2rad(PchipInterpolator(spec['times'],spec['degrees'])(t))[:,None]).as_matrix()
    q=R.from_matrix(np.linalg.solve(w[:,rig.parents[i],:3,:3],turn@w[:,i,:3,:3])).as_quat()
    q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None];settrack(i,'rotation',q)
    if name=='Death':
        i=rig.names['B_L_Hand'];par=w[:,rig.parents[i]];sock=w[:,rig.names['Socket_Sword']]@np.linalg.inv(gg.C)
        offset=PchipInterpolator(rp['times'],rp['shift_socket_Zup'])(np.clip(t,min(rp['times']),max(rp['times'])))
        shift=sock[:,:3,:3]@offset[:,:,None]
        tr=np.linalg.solve(par,w[:,i])[:,:3,3]+np.linalg.solve(par[:,:3,:3],shift)[:,:,0];settrack(i,'translation',tr)
g.json,g.bin=compact(g.json,g.bin);g.write(EXPORT)
