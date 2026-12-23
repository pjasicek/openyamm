# creatures that cast a spell or shoot an elemental missile, whose event for that role has no glow and no effect
import re,csv,yaml
B='assets_dev/engine/data_tables/monster_data.txt'
rows=[r for r in csv.reader(open(B,encoding='latin1'),delimiter='\t') if r and r[0].isdigit()]
W={}
for w in ('mm6','mm7','mm8'):
    for e in yaml.safe_load(open(f'assets_dev/worlds/{w}/models/actors.yml')).get('actors') or []: W[e['descriptor']]=(w,e)
PLAIN={'','0','arrow','rock','fireAr'.lower(),'arrowf'}
out={}
for r in rows:
    d=r[2]
    if d not in W: continue
    w,e=W[d]; ev=(e.get('animation') or {}).get('events') or {}
    spells=[c for c in r[20:29] if re.search(r',[ENMG],\d+',c)]
    att=[c.strip() for c in (r[19],r[23])]; 
    def has(role): x=ev.get(role) or {}; return any(k in x for k in('glow','effect','effects'))
    need=[]
    if spells and not has('cast'): need.append('cast '+spells[0].split(',')[0])
    if any(a.lower() not in PLAIN and not a.isdigit() for a in att) and not has('attack_ranged'): need.append('ranged '+'/'.join(att))
    if need: out.setdefault((w,e.get('model','').split('/')[-1]),[]).append((r[0],d,need,ev.get('cast'),ev.get('attack_ranged'),list((e.get('sockets') or {}))))
for k,v in sorted(out.items()): print(k,[(x[0],x[2]) for x in v],'\n    cast',v[0][3],'ranged',v[0][4],'sockets',v[0][5])
print(len(out))
