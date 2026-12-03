from common import *
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from merge_head_material import compact
g=Glb(ROOT/'work/grounded.glb');m=Model(g);doc=g.json;ids={n['name']:i for i,n in enumerate(doc['nodes'])}
corr=json.loads((ROOT/'work/arm-windows.json').read_text())
for a in doc['animations']:
    name=a['name'];samples=corr[name];t=np.array(samples['t']);loop=name in ('Walk2','Jog','Standing','Walking','Running')
    mode='wrap' if loop else 'nearest'
    for s in 'LR':
        r=samples['arms'][s];amp=np.array(r['angle_deg'],float)
        if not amp.any():continue
        expanded=maximum_filter1d(amp,size=13,mode=mode)
        amp=gaussian_filter1d(expanded,2.4,mode=mode)
        axis=np.array(r['axis_zup'])[:,[0,2,1]]*[1,1,-1]
        j=ids[f'B_{s}_UpperArm'];ch=next(c for c in a['channels'] if c['target']==dict(node=j,path='rotation'));sam=a['samplers'][ch['sampler']]
        keys=g.accessor(sam['input']).ravel();old=R.from_quat(g.accessor(sam['output']))
        par=m.parent[j];w=np.stack([m.world(m.sample(name,float(k)))[par,:3,:3] for k in keys])
        ax=unit(np.stack([np.interp(keys,t,col) for col in axis.T],axis=1));local=unit(np.linalg.solve(w,ax[:,:,None])[:,:,0])
        if loop:local[-1]=local[0];amp[-1]=amp[0]
        vals=(R.from_rotvec(local*np.radians(np.interp(keys,t,amp))[:,None])*old).as_quat()
        vals[1:]*=np.cumprod(np.where((vals[:-1]*vals[1:]).sum(1)<0,-1.,1.))[:,None];sam['output']=g.append_accessor(vals,'VEC4')
# Native ACT highlight ratios differ by tier. Keep the brightest ridges readable and grade only painted regions.
for mat in doc['materials']:
    ex=mat.get('extras',{})
    if 'openyamm_region_ramps' not in ex:continue
    tier=mat['name'].split('_')[1]
    factors={'A':(.86,.91),'B':(.88,.93),'C':(.76,.87)}[tier]
    for ramp,gain in zip(ex['openyamm_region_ramps'],factors):
        v=np.asarray(ramp['colors']);a=np.linspace(0,1,len(v))
        ramp['colors']=(v*(gain+(.98-gain)*a**3)[:,None]).tolist()
g.json,g.bin=compact(doc,g.bin);g.write(ROOT/'work/revised.glb')
