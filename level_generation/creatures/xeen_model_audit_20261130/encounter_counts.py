import yaml,glob,collections,re
rows={}
for l in open('assets_dev/worlds/xeen/data_tables/monster_data.txt',encoding='latin1'):
    f=l.split('\t')
    if f[0].isdigit(): rows[int(f[0])]=(f[1],f[2])
pic2={}
for i,(n,d) in rows.items(): pic2[d]=n
cnt=collections.Counter(); maps=collections.defaultdict(set)
for p in sorted(glob.glob('assets_dev/worlds/xeen/maps/*.scene.yml')):
    stem=p.split('/')[-1].split('.')[0].replace('xeen_','')
    txt=open(p).read(); i=txt.find('\n  actors:\n')
    if i>=0:
        lines=[]
        for l in txt[i+11:].split('\n'):
            if l.startswith('    ') or l=='': lines.append(l)
            else: break
        for a in yaml.load('\n'.join(l[4:] for l in lines),Loader=yaml.CSafeLoader) or []:
            m=a['monster_info_id']
            if m in rows: d=rows[m][1]; cnt[d]+=1; maps[d].add(stem)
ms={}
for l in open('assets_dev/worlds/xeen/data_tables/map_stats.txt',encoding='latin1'):
    f=l.rstrip('\n').split('\t')
    if len(f)>28 and f[0].strip().isdigit():
        sl=[]
        for k in range(3):
            app=f[19+k*4].strip(); m=re.match(r'(\d+)-(\d+)',app); sl.append((f[17+k*4],(int(m.group(1))+int(m.group(2)))/2 if m else 1))
        ms[f[2].split('.')[0]]=sl
for p in glob.glob('assets_dev/worlds/xeen/maps/*.scene.yml'):
    stem=p.split('/')[-1].split('.')[0]
    txt=open(p).read(); i=txt.find('\nspawns:\n')
    if i<0 or stem not in ms: continue
    for m in re.finditer(r'type_id: (\d+)\n\s+index: (\d+)',txt[i:]):
        if m.group(1)!='3': continue
        idx=int(m.group(2))
        if idx<1: continue
        slot=(idx-1)%3; band=(idx-1)//3  # 0 A,1 B,2 C,3 mix
        pic,avg=ms[stem][slot]
        tiers=['A','B','C'] if band>=3 else ['ABC'[band]]
        for t in tiers:
            d=f'{pic} {t}'; cnt[d]+=avg/len(tiers); maps[d].add(stem.replace('xeen_','')+'*')
import json
json.dump({d:[round(n,1),sorted(maps[d]),pic2.get(d,'')] for d,n in cnt.items()},open('level_generation/creatures/xeen_model_audit_20261130/tiercounts.json','w'),indent=0)
import sys
for d in sys.argv[1:] if len(sys.argv)>1 else []: pass
