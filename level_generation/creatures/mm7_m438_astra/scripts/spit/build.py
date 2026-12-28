"""Zombie's blood spit: builds the changed library and rows from the live files. build.py mount | install"""
import os,sys,re
R='/home/pjasicek/github/OpenYAMM/'; W=R+'level_generation/creatures/mm7_m438_astra/work/spit/'
L='engine/effects/authored/library.yml'; Y='worlds/mm7/models/actors.yml'
EFFECT=open(W+'effect.yml').read()
lib=open(R+'assets_dev/'+L).read(); rows=open(R+'assets_dev/'+Y).read()
if 'openyamm:fx/blood_spit' in lib: lib=re.sub(r'- id: openyamm:fx/blood_spit\n(?:[ ].*\n)+(?:- id: openyamm:fx/blood_spit_x\n)?','',lib)
lib=lib.rstrip('\n')+'\n'+EFFECT
SOCK="    sockets:\n      mouth: {node: B_Head, offset: [0.004, -0.004, 0.128]}\n"
FID="""      fidget:
        effects:
        - {id: "openyamm:fx/blood_spit", socket: mouth, start: 0.63, end: 0.9}
        - {id: "openyamm:fx/blood_spit", socket: mouth, start: 1.1, end: 1.24}
"""
for t in 'ABC':
    i=rows.index(f'- descriptor: Zombie {t}\n'); j=rows.find('\n- descriptor',i+5); j=len(rows) if j<0 else j; b=rows[i:j]
    assert 'mm7_m438.glb' in b
    b=re.sub(r'    sockets:\n      mouth:.*\n','',b); b=re.sub(r'      fidget:\n        effects:\n(?:        - .*\n)+','',b)
    a='    events:\n'; assert b.count(a)==1; b=b.replace(a,SOCK+a)
    a='      attack_ranged: {impact: 0.600}\n'; assert b.count(a)==1; b=b.replace(a,a+FID); rows=rows[:i]+b+rows[j:]
root=W+'mount/' if sys.argv[1]=='mount' else R+'assets_dev/'
for p,s in ((L,lib),(Y,rows)):
    f=root+p; os.makedirs(os.path.dirname(f),exist_ok=True); n=f+'.leadf_new'; open(n,'w').write(s); os.chmod(n,os.stat(R+'assets_dev/'+p).st_mode&0o777); os.replace(n,f); print(f)
