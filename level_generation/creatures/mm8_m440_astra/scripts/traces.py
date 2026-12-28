"""Specialise the shared read-only gates for this rig. Keep temporary copies private."""
from view import P,new,old,OUT,Model
import sys,subprocess,shutil
m=Model(new)
clips=[a['name'] for a in m.g.j['animations']]
source=P.parent/'opus_wave'
tmp=P/'work/tmp'
shutil.copyfile(P/'scripts/fk.py',tmp/'fk.py')
def run(name,code,*args,add=False):
    f=tmp/(name+'.py')
    f.write_text(code)
    with (OUT/(name+'.txt')).open('a' if add else 'w') as stream:
        subprocess.run([sys.executable,str(f),*args],check=True,stdout=stream)
def read(name):return (source/'motion_trace'/(name+'.py')).read_text()
g=str(new/'mm8_m440.glb')
h=str(old/'mm8_m440.glb')
s=read('energy')
rows=[('Ogre NEW','mm8_m440',g,'Attack','R'),('Installed','mm8_m440',h,'Attack','R')]
run('energy',s[:s.index('rows=[')]+'rows='+repr(rows)+'\n'+s[s.index('keep={}'):])
s=read('arm_spin')
run('arm_spin',s[:s.index('old=')]+f'old={h!r}\n'+s[s.index('for lab,p'):].replace("'new',None",f"'new',{g!r}").replace('mm6_dwa1','mm8_m440').replace('range(12,26)','range(1,len(t))'))
s=read('cloth_motion')
run('cloth_motion',s[:s.index("report('mm7")].replace('g=G(m)',f'g=G(m,{g!r})')+
    f"for c in {clips!r}:report('mm8_m440',c,lambda d:d.startswith(('Skirt','Front')),'B_Pelvis',['B_R_Calf','B_L_Calf'],'skirt and rag')\n")
run('robe_wobble',read('robe_wobble').replace(",('locks','Lock')",""),g,*clips)
s=(P.parent/'mm7_m342_astra/review/inputs/wax_probe.py').read_text()
run('wax_probe',s[:s.index('OUT =')]+f"OUT = Path({str(tmp)!r})\nMODELS = {{'old':Path({h!r}),'S5':Path({g!r})}}\n"+s[s.index('def images'):])
s=(source/'attack_review/arm_in_body.py').read_text()
s=s.replace('mm8_m460_staff_opus.glb','mm8_m440_club_astra.glb').replace('mm8_m460_opus',P.name).replace('mm8_m460','mm8_m440').replace('Staff','Club')
for i,c in enumerate(clips):
    run('arm_in_body',s,c,'.955',add=i>0)
s=(source/'attack_review/trace.py').read_text()
s=s.replace("ROOT / f'assets_source/worlds/{w}/models'",f'Path({str(new)!r})')
run('trace',s,'mm8','mm8_m440','Attack','Club','mm8_m440_club_astra.glb')
