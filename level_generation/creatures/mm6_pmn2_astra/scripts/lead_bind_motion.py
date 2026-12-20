"""Lead, round 6b: strides and impacts of the MM9-retargeted clips in the six mage rows. New inode (hard-linked play roots)."""
import os, re, shutil, tempfile
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..'))+'/'
ROWS={'assets_dev/worlds/mm6/models/actors.yml':['PeasantM2 A','PeasantM2 B','PeasantM2 C'],
      'assets_dev/worlds/xeen/models/actors.yml':['Xeen Madman A','Xeen Madman C','Xeen Madman D']}
IMPACT={'attack_melee':'0.8','attack_ranged':'0.8','cast':'0.767'}
for rel,names in ROWS.items():
    path=REPO+rel; text=open(path).read(); L=text.split('\n')
    for name in names:
        s=L.index(f'- descriptor: {name}'); e=next(i for i in range(s+1,len(L)+1) if i==len(L) or re.match(r'\S',L[i])); b=L[s:e]
        assert any('mm6_pmn2.glb' in l for l in b)
        for old,new in (('stride_length: 1.304','stride_length: 1.375'),('run_stride_length: 1.869','run_stride_length: 1.954')):
            h=[i for i,l in enumerate(b) if l.strip()==old]; assert len(h)==1,(name,old,h); b[h[0]]=b[h[0]].replace(old,new)
        ev=next(i for i,l in enumerate(b) if l.strip()=='events:'); role=None; n=0
        for i in range(ev+1,len(b)):
            if re.match(r'  \S',b[i]): break
            m=re.match(r'\s+(attack_melee|attack_ranged|cast):',b[i]); role=m.group(1) if m else role
            if 'impact: 0.98' in b[i]: b[i]=b[i].replace('impact: 0.98','impact: '+IMPACT[role]); n+=1
        assert n==3,(name,n)
        for i,l in enumerate(b):
            if 'The staff sweeps from the brow to the target and points at it 0.98 s into Attack/Cast;' in l:
                b[i]='    # Clips retargeted from MM9 (Lich King strike and thrust): the staff head points at the target at the impact;'
        L[s:e]=b
    fd,tmp=tempfile.mkstemp(dir=os.path.dirname(path)); os.close(fd); open(tmp,'w').write('\n'.join(L)); shutil.copymode(path,tmp)
    assert open(path).read()==text; os.replace(tmp,path); print('bound',names)
