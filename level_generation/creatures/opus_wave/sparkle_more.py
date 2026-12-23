"""Rise of Baa and Xeen: heights of the creatures that get sparkles; casters and elemental shooters with none."""
import yaml,csv,re,json,struct,glob,sys
T={}
for p in glob.glob('assets_dev/**/*monster_data*.txt',recursive=True):
    for r in csv.reader(open(p,encoding='latin1'),delimiter='\t'):
        if len(r)>28 and r[0].isdigit(): T.setdefault(r[2],(p.split('/')[1:4],r))
def height(m):
    b=open('assets_dev/'+m,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); lo=[9e9]*3; hi=[-9e9]*3
    for me in j['meshes']:
        for pr in me['primitives']:
            a=j['accessors'][pr['attributes']['POSITION']]
            if 'min' not in a:
                import numpy as np
                v=j['bufferViews'][a['bufferView']]; o=28+n+v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',12); q=np.ndarray((a['count'],3),'<f4',b,o,(st,4)); a['min']=q.min(0).tolist(); a['max']=q.max(0).tolist()
            for i in range(3): lo[i]=min(lo[i],a['min'][i]); hi[i]=max(hi[i],a['max'][i])
    return hi[1]-lo[1]
PLAIN={'','0','arrow','rock','firear','arrowf','dagger','bolt'}
for f in('assets_dev/engine/layers/rise_of_baa/actors.yml','assets_dev/worlds/xeen/models/actors.yml'):
    print('==',f); H={}; N={}; miss=0
    for e in yaml.load(open(f),Loader=yaml.CSafeLoader)['actors']:
        m=e['model'].split('/')[-1]; ev=(e.get('animation') or {}).get('events') or {}
        if any('glow' in (x or {}) for x in ev.values()): H.setdefault(m,[]).append(height(e['model'])*e.get('scale',1))
        t=T.get(e['descriptor'])
        if not t: miss+=1; continue
        r=t[1]; sp=[c for c in r[20:29] if re.search(r',[ENMG],\d+',c)]; at=[r[19],r[23]]
        has=lambda q:any(k in (ev.get(q) or {}) for k in('glow','effect','effects'))
        need=[]
        if sp and not has('cast'): need.append('cast '+'/'.join(x.split(',')[0] for x in sp))
        if any(a.strip().lower() not in PLAIN and not a.isdigit() for a in at) and not has('attack_ranged'): need.append('ranged '+'/'.join(at))
        if need: N.setdefault(m,[]).append((e['descriptor'],need,ev.get('cast'),ev.get('attack_ranged'),(e.get('animation') or {}).get('sockets')))
    print('no stats row',miss); print('heights',{k:(round(min(v)),round(max(v))) for k,v in H.items()})
    for k,v in N.items(): print(k,sorted({'; '.join(x[1]) for x in v})[:4],'| cast',v[0][2],'ranged',v[0][3],'sockets',v[0][4])
