"""Readable summary of the individual gate outputs. Keep the raw probes alongside it."""
from pathlib import Path
import numpy as np,re
A=Path(__file__).resolve().parents[1]/'review/stopB2'
def table(name):return np.genfromtxt(A/(name+'.tsv'),delimiter='\t',names=True,dtype=None,encoding='utf-8')
def lines(name):return (A/(name+'.txt')).read_text().splitlines()
def row(*args):
    print('| '+' | '.join(str(v) for v in args)+' |')
def header(*args):
    row(*args)
    row(*['---']*len(args))
stats=table('kinematics')
turns=table('turns')
print('# Motion measurements on the delivered GLB pair\n')
print(f"{sum(stats['count'])} keys, including both names for the gaits. All distances in mm. Angles in degrees. Steps are measured at 30 Hz. See report.md for definitions.\n")
print('## Wrist coverage\n')
print('Widths and lengths are in millimetres. Angles are absolute maxima. Ray counts include all four colour levels.\n')
arms=table('wrists')
rays=table('cuff')
header('Clip','Side','Keys','Upper min','Upper max','Forearm min','Forearm max','Bend','Sideways','Midpoint error','Depth min','Rays','Miss','Outside')
for clip in stats['role']:
    for side in ('R','L'):
        u=arms[(arms['clip']==clip)&(arms['side']==side)]
        w=rays[(rays['clip']==clip)&(rays['side']==side)]
        assert len(w)==4*len(u)>0 and w['miss'].sum()==w['outside'].sum()==0
        row(clip,side,len(u),u['upper_mm'].min(),u['upper_mm'].max(),u['forearm_mm'].min(),u['forearm_mm'].max(),
            abs(u['bend_deg']).max(),abs(u['side_deg']).max(),u['twist_offset_mm'].max(),w['depth_mm'].min(),
            w['rays'].sum(),w['miss'].sum(),w['outside'].sum())
print('\n## Clearance and kinematics\n')
print('Joints and kinematics tables, with measurements from the individual clip TSVs. Arm is the closer arm to the doublet. Crossings count arm edges through the doublet and boot edges through the outside of the skirt. The last three columns are the largest changes in rotation.\n')
header('Clip','Keys','Air','Arm','Arm crossings','Boot crossings','Belt crossings','Knee','Wrist','Both hands apart','Pouch','Skirt','Floor','R hand','L hand','Club')
for r in stats:
    q=table(r['role'])
    row(r['role'],r['count'],r['air'],min(min(q['L_arm']),min(q['R_arm'])),r['armEdgesInBody'],r['bootEdgesInRobe'],r['armEdgesInBelt'],
        max(r['L_knee'],r['R_knee']),max(r['L_wrist'],r['R_wrist']),*[r[k] for k in ('arms','purse','dress','floor','R_HandStep','L_HandStep','ClubStep')])
print('\n## Live head turns\n')
print(f"Closest vertices across {len(turns)} poses in turns.tsv. Frame and signs for the closest corner of each clip are in checks.log and corners.jpg.\n")
header('Role','Keys × corners','Chin to collar','Head to left forearm','Head to right forearm','Head to club')
for name in stats['role']:
    x=turns[turns['role']==name]
    if len(x):row(name,len(x),*[min(x[k]) for k in ('chin','left','right','club')])
print('\n## Motion trace\n')
print('Largest absolute axial rotations of the right arm (arm_spin.txt). The remaining columns give cloth displacement per key and the percentage moving back on itself (cloth_motion.txt), then the 95th percentile and maximum wobble (robe_wobble.txt).\n')
spins={}
for line in lines('arm_spin'):
    if 'time bend' in line:
        a=spins[line.split()[0]]=[]
    elif '|' in line:
        a.append([abs(float(line.split('|')[i].split()[0])) for i in [1,3,4]])
motion={}
for line in lines('cloth_motion'):
    if line.startswith('=='):a=motion[line.split()[2]]=[]
    elif re.match(r'^\s*\d',line):
        data=line.split('|')
        a.append([float(data[0].split()[3]),float(data[1])])
header('Clip','Upper arm','Forearm','Hand','Cloth step','Reversal %','Wobble p95','Max')
for line in lines('robe_wobble'):
    q=line.split()
    if not q:continue
    k=q[0]
    row(k,*np.max(spins[k],0),*np.max(motion[k],0),q[5],q[7])
print('\n## Approximate arm-in-body flags\n')
print('Peak count and depth from arm_in_body.txt. Each raw FLAGS line also identifies the parts. Use clearance.md and the edge counts above for the actual surface checks.\n')
header('Clip','Peak vertices','Max depth (cm)','Total flagged samples','Outside seam')
for line in lines('arm_in_body'):
    if 'x = his left' in line:q=[]
    elif line.startswith('FLAGS'):
        cell=line.split()
        row(cell[1],*np.max(q,0),cell[2],cell[7])
    elif line.count('|')==8 and line[0:2].strip().isdigit():q.append(list(map(float,line.split('|')[7].split())))
