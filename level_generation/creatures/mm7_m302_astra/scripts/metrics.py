from draw import *
from collections import Counter
import csv
print('triangles',len(F)-len(cf),'club',len(cf),Counter(parts[F[:-len(cf),0]]))
print(len(g.j['skins'][0]['joints']),'joints')
for a in g.j['animations']:
    c=a['name'];t,w=g.world(c);output=[]
    for i,sec in enumerate(t):
        M={k:m[i] for k,m in w.items()}
        pt=lambda k:M[k][:3,3]
        q=lambda k:M[k][:3,:3]
        v,n=pose(M)
        info=dict(time=sec)
        for tag in np.unique(parts):
            info[tag]=round(float(v[parts==tag,1].min()*1000),2)
        for s in 'RL':
            b='B_'+s+'_'
            info[s+'wrist']=np.degrees(Rot.from_matrix(q(b+'Forearm').T@q(b+'Hand')).magnitude())
            th,kn,ft=[pt(b+k) for k in ('Thigh','Calf','Foot')]
            mid=kn-th-(ft-th)*((kn-th)@(ft-th))/np.linalg.norm(ft-th)**2
            pole=q(b+'Foot').T@mid
            info[s+'knee']=np.degrees(np.arctan2(pole[0],pole[2]))
            info[s+'length']=np.linalg.norm(ft-kn)
        tip=pt('Sword')+q('Sword')@cv[np.linalg.norm(cv,axis=1).argmax()]
        info.update(dict(zip(('x','y','z'),tip)))
        output.append(info)
    with (R/(c+'.csv')).open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=info.keys());writer.writeheader();writer.writerows(output)
    print(c,len(t),float(t[-1]),'min',min((v,k,i) for i,o in enumerate(output) for k,v in o.items() if k in parts),
          'max shin',max(o[s+'length'] for o in output for s in 'LR'),'knees',*[round(max(abs(o[s+'knee']) for o in output),1) for s in 'LR'],
          'wrist',*[round(max(abs(o[s+'wrist']) for o in output),1) for s in 'LR'])
    if c=='Dead':print(output[-1])
