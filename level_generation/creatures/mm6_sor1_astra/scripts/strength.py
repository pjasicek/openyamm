from motion import *
import contextlib,io
original=(P/'review/inputs/motion_strength.py').read_text().split('for p in sys.argv')[0]
original=original.replace("'B_Pelvis','Bip01'","'B_Pelvis','Bip01 Pelvis','Bip01'").replace("'Bip01 L Hand'", "'Bip01 L Hand','Bip01 L Finger0'")
original=original.replace("print(' | '.join(out))", "values[an['name']]=[float(np.linalg.norm(np.ptp(pos['chest'],axis=0))*100),float(np.degrees(np.ptp(hp)))]; print(' | '.join(out))")
lib={}
comparison={}
exec(original,lib)
lines={}
for key,f in [('old',root/'assets_source/worlds/mm6/models/mm6_sor1.glb'),('king',root/'assets_source/worlds/mm9/models/mm9_lichking.glb'),('Astra',W/'check.glb')]:
    lib["values"]=comparison[key]={}
    with contextlib.redirect_stdout(io.StringIO()) as buff:lib['run'](f,list(clips)+[n for n,_ in clips.values()]+['Fidget','Hit'])
    lines[key]={x.split()[0]:x for x in buff.getvalue().splitlines()}
rows=[]
for role,(src,n) in clips.items():
    for key in lines:
        x=lines[key].get(src if key=='king' else role,'—')
        rows.append(f'{role:9} {key:6} {x}')
        print(rows[-1][:81],x.split('|')[-1])
(out/'strength.txt').write_text('\n'.join(rows)+'\n')

def length(p):
    return sum(np.linalg.norm(x) for x in np.diff(p,axis=0))
donor_length=length(read(king)[0][20:23])
ours=length(bind[[index['L '+b] for b in ('Thigh','Calf','Foot')],:3,3])
report=dict(leg_mm=[ours,donor_length])
for role,(src,n) in clips.items():
    if role=='Dead':continue
    values=[comparison[k].get(role if k!='king' else src) for k in ('old','king','Astra')]
    r=np.array(values[2])/np.maximum(.001,values[1])*[donor_length/ours,1]
    report[role]=dict(raw=values,ratios=r.tolist())
    print(role,' vs. scaled King',np.round(r,3))
    assert min(r)>.85 and (not values[0] or np.all(np.array(values[2])>values[0]))
(out/'strength.json').write_text(json.dumps(report,indent=2))
