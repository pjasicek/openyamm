"""Compact tables from the raw gates, and platform-specific clip contract checks."""
from view import *
from scipy.spatial.transform import Rotation
import re,csv
m=Model(new)
for i,mesh in enumerate(m.g.j['meshes'][:4]):
    assert len(mesh['primitives'])==2
    assert all('TEXCOORD_0' in q['attributes'] for q in mesh['primitives'])
    assert len(mesh['primitives'][0]['extensions']['KHR_materials_variants']['mappings'])==3
    if i<2:
        mats=np.load(P/('work/M440'+('_LOD1' if i else '')+'.npz'))['mat']
        assert np.sum(mats=='Amber')==24 and np.sum(mats=='White')==32 and np.sum(mats=='Dark')>=8
out=(OUT/'joint_summary.csv').open('w')
csvout=csv.writer(out)
csvout.writerow(['clip','samples','arm_signed_estimate_cm','worst_second','elbow_out_min_cm','upper_spin_max_deg_100ms','hand_max_head_heights_s','mail_wobble_p95_mm','rag_wobble_p95_mm'])
logs={k:(OUT/(k+'.txt')).read_text().splitlines() for k in ('arm_in_body','scan','robe_wobble')}
contacts=(OUT/'contact.txt').read_text()
assert ' frames ' not in contacts and contacts.count('gazes, max wrist')==10
for line in logs['robe_wobble']:
    assert max(map(float,line.split(':')[-1].split()))<=10,line
arms={}
for line in logs['arm_in_body']:
    if 'x = his left' in line:
        c=line.split()[0];arms[c]=[]
    if re.match(r'^\s*\d+\s+\d+\.',line):
        row=line.split('|')
        arms[c].append([float(row[0].strip().rstrip('*').split()[-1]),float(row[-2].split()[-1])])
for a in m.g.j['animations']:
    c=a['name']
    t,W,M=m.world(c)
    elbow=W['B_R_Forearm'][:,:3,3]-W['B_R_UpperArm'][:,:3,3]
    outside=-(elbow*W['B_Spine2'][:,:3,0]).sum(1)*100
    lines=[x for x in logs['robe_wobble'] if x.startswith(c+' ')]
    cloth=[float(re.search('95% +([.0-9]+)',l)[1]) for l in lines]
    scan=next(l for l in logs['scan'] if l.startswith('mm8_m440 '+c+' '))
    spins=[int(x) for x in re.findall(r'arm spin (\d+)',scan)]
    hands=[float(x) for x in re.findall(r'hand ([.0-9]+)/s',scan)]
    sec,depth=max(arms[c],key=lambda q:q[1])
    csvout.writerow([c,len(t),depth,sec,round(outside.min(),1),max(spins),max(hands),*cloth])
out.close()
t,W,_=m.world('Attack')
assert abs(t[-1]-1.6)<1e-5
q=W['Club'][:,:3,3]
disp=np.linalg.norm(q[0]-q[np.argmin(abs(t-26/30))])
assert disp>.4
assert np.allclose(m.pose('Death',-1)[0],m.pose('Dead',0)[0])
assert len(m.names)<=110 and len(m.f[m.f[:,0]<m.count])<=12000
print('Club displacement at 26/30',disp,'m. Attack seconds',t[-1],'Death/Dead exact.',len(m.names),'joints.')
for key in ('stride','extra_run','geometry','winding'):
    print(key,(OUT/(key+'.txt')).read_text().strip().splitlines()[-1])
print('All clip keys',sum(len(m.world(a['name'])[0]) for a in m.g.j['animations']))
print('Live clip keys',sum(len(m.world(a['name'])[0]) for a in m.g.j['animations'] if a['name'] not in ['Dead','Death']))
for line in (OUT/'see_through.txt').read_text().splitlines():
    if 'rays' in line:print(line)
v=m.pose('Standing',0)[0][:m.count][m.parts=='Face']*1000
for h in (1250,1300,1360,1400):
    q=v[np.abs(v[:,1]-h)<14]
    if len(q):print('face width at',h,'mm',np.ptp(q[:,0]))
for key in ('arm_spin','arm_in_body','contact','sway','energy','trace','attack','cloth_motion','robe_wobble','wax_probe'):
    assert (OUT/(key+'.txt')).stat().st_size>100,key
for c in arms:
    for pre in ('clip_', 'wrist_'):
        assert (OUT/(pre+c+'.jpg')).is_file()
assert len(arms)==10

# The gait probe's "stance" is a distance. Measure time on the ground separately on actual GLB keys.
for c in ('Walking','Jog','Sprint','Running'):
    t,W,_=m.world(c)
    contact=[]
    for side in 'RL':
        mask=np.isin(m.parts,['Foot'+side,'Toes'+side])
        contact.append([np.max(abs(m.pose(c,k)[0][:m.count][mask,1].min()))<.00001
                        and W['B_'+side+'_Foot'][k,1,1]>.99999 for k in range(len(t)-1)])
    a,b=np.array(contact)
    print(c,'flat keys excluding repeated end',a.sum(),b.sum(),'of',len(a),'both flat',(a&b).sum(),'flight',(~(a|b)).sum())
    pitch=np.degrees(np.arcsin(W['Club'][:,1,2].clip(-1,1)))
    print('  Club elevation deg %.2f to %.2f'%(pitch.min(),pitch.max()))
    if c=='Walking':assert (a&b).any() and np.all(a|b) and min(a.mean(),b.mean())>.55
for label,model in [('Installed',Model(old)),('S5',m)]:
    t,W,_=model.world('Attack')
    pos=lambda k:W['B_'+k][:,:3,3]
    across=pos('L_UpperArm')-pos('R_UpperArm')
    y=np.degrees(np.unwrap(np.arctan2(-across[:,2],across[:,0])))
    yaw=y-y[0]
    k=np.argmax(abs(yaw))
    print(label,'shoulder line yaw from start min/max and arc deg',np.round([yaw.min(),yaw.max(),np.ptp(yaw)],2))
    ua=unit(pos('R_Forearm')-pos('R_UpperArm'))
    fa=unit(pos('R_Hand')-pos('R_Forearm'))
    bend=np.degrees(np.arccos((ua*fa).sum(1).clip(-1,1)))
    print('  elbow flexion at maximum turn %.1f deg at %.3f'%(bend[k],t[k]))
    if model is m:
        cap=W['Club'][:,:3,3]+1.022*W['Club'][:,:3,2]
        print('  cap minus right shoulder xyz at maximum turn',np.round((cap-pos('R_UpperArm'))[k],4))
        mid=.5*(pos('L_UpperArm')+pos('R_UpperArm'))
        lean=unit(mid-pos('Pelvis'))
        print('  shoulder midpoint over pelvis lean from vertical max %.1f deg'%np.degrees(np.arccos(lean[:,1])).max())
        print('  hip rise/fall',np.round([pos('Pelvis')[:,1].max(),pos('Pelvis')[:,1].min()],4))

# Verify the delivered strips at native resolution after all render jobs finish.
from PIL import Image
date=max(x.stat().st_mtime for x in new.glob('*.glb'))
rows=[]
for prefix in ('clip_', 'wrist_'):
    assert len(list(OUT.glob(prefix+'*.jpg')))==10
for f in sorted(OUT.iterdir()):
    if f.suffix not in ('.jpg','.png'):
        continue
    if not f.name.startswith('a4_'):assert f.stat().st_mtime>=date, f
    with Image.open(f) as im:
        im.load()
        if f.name.startswith(('clip_','wrist_')):
            assert im.height>=3200 and im.width>=2800, f
        rows.append(f'{f.name} {im.width} x {im.height}')
(OUT/'boards.txt').write_text('\n'.join(rows)+'\n')
print(len(rows), 'boards decoded')
