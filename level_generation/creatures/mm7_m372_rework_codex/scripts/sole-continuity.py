"""Measure sole patch travel and roll at the authored and bound clocks, including the wrap."""
from common import P, np, json
from hashlib import sha256
g=P/'review/gates'
d=json.loads((g/'dense.json').read_text())
out={}
for version in ('installed','revised','desktop'):
    out[version]={}
    for clip in ('Walking','Walk2','Jog'):
        a=np.genfromtxt(g/f'{version}_{clip}.csv',delimiter=',',names=True)
        record=d[version][clip]
        modes={'clip':1/record['duration'],'game':record['rates']['standard']['cycles_per_second']}
        for mode,rate in modes.items():
            dest=out[version].setdefault(clip,{})[mode]={}
            phase=np.arange(480)/480
            for side in 'LR':
                for key,fields in [('patch_xz',('patch_x','patch_z')),('sole_y',('sole_y',)),('heel_y',('heel_y',)),('toe_y',('toe_y',))]:
                    def sample(t):
                        return np.column_stack([np.interp(t%1,a['phase'],a[side+f]) for f in fields])
                    at=sample(phase);ahead=sample(phase+rate/48);back=sample(phase-rate/48)
                    dd=np.linalg.norm(ahead+back-2*at,axis=1)*1000
                    dest[side+'_'+key]={'peak_second_diff_mm':round(float(dd.max()),3),'at_phase':round(float(phase[dd.argmax()]),4),'seam_mm':round(float(dd[0]),3)}
assert out['desktop']==out['revised']
src=P/'export/mm7_m372.glb'
(g/'sole-continuity.json').write_text(json.dumps(dict(source=sha256(src.read_bytes()).hexdigest(),measurements=out),indent=1)+'\n')
