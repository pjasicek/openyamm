"""Stage unmodified read-only probes and adjust project-specific paths/selections in private copies."""
from pathlib import Path
P=Path(__file__).resolve().parents[1]
D=P.parent
O=D/'opus_wave'
A=O/'attack_review'
T=O/'motion_trace'
S=D/'claude_shared'
out=P/'work/probes'
out.mkdir(exist_ok=True)
def write(src,text=None,name=None):
    (out/(name or src.name)).write_text(src.read_text() if text is None else text)
for f in [O/'check_glb.py',O/'see_through.py',S/'look_check.py',S/'gait_gate.py',T/'scan.py',T/'fk.py',A/'energy.py']:write(f)
g=S/'postprocess/gait_gate.py'
write(g,g.read_text().replace('Path(__file__).resolve()',repr(str(g))).replace(repr(str(g))+'.parent','Path('+repr(str(g))+').parent'),'stride.py')
a=A/'arm_in_body.py'
write(a,a.read_text().replace(str(A),str(out)).replace('mm8_m460_opus',P.name).replace('mm8_m460','mm7_m430').replace('staff_opus','dagger_astra').replace('Staff','Dagger').replace('if sw: T_,B_=B_,T_', '# Reverse grip, point is already the lower end').replace('from 6 cm','from 9 cm'))
a=T/'arm_spin.py'
write(a,a.read_text().split('old=')[0]+"""for lab,p in [('candidate',sys.argv[1])]:
    g=G('',p); t,W=g.world('Attack')
"""+a.read_text().split("t,W=g.world('Attack')")[1].replace('range(12,26)','range(1,len(t))'))
a=T/'energy.py'
write(a,a.read_text().split('rows=')[0]+"""rows=[('NEW','',sys.argv[1],'Attack','R'),('installed','',sys.argv[2],'Attack','R')]
keep={}"""+a.read_text().split('keep={}')[1],'motion_energy.py')
a=T/'cloth_motion.py'
write(a,a.read_text().split("report('mm7")[0].replace('g=G(m);','g=G("",sys.argv[1]);')+"""
for c in sys.argv[2:]:
    for k in ('Skirt','ShredsR','ShredsL','Lock','Front'):
        report('m430',c,lambda d:d.startswith(k),'B_Pelvis' if k=='Skirt' else 'B_'+k[-1]+'_Forearm' if k.startswith('Shreds') else 'B_Spine2',['B_Pelvis','B_R_Hand'],k)
""")
a=T/'robe_wobble.py'
write(a,a.read_text().replace(str(T),str(out)))

a=D/'mm7_m342_astra/review/inputs/wax_probe.py'
write(a,a.read_text().split('OUT =')[0]+f"OUT = Path({str(P/'work/tmp')!r})\nMODELS = {{'m430': Path({str(P/'export/mm7_m430.glb')!r})}}\n\ndef images"+a.read_text().split('def images')[1])
write(D.parent/'decorations/mm8_3d/animated/scripts/check_winding.py')
# Keep Sprint's last partial interval and use its authored key times for the arm check.
a=out/'arm_in_body.py'
a.write_text(a.read_text().replace('exec(src)',"""exec(src.replace('times=np.arange(round(T1*30)+1)/30', 'times=next(iter(ch.values()))[0]'))"""))
# Reuse identical skin samples between the five cloth regions of each clip.
a=out/'cloth_motion.py'
a.write_text(a.read_text().replace('g=G("",sys.argv[1]); t,V,dom,W,idx=skinned(g,clip);','t,V,dom,W,idx=samples;').replace("for c in sys.argv[2:]:","for c in sys.argv[2:]:\n    samples=skinned(G('',sys.argv[1]),c)"))

# Same 14 directions, grid and ray test. Batch the ray origins to keep the Python loop inexpensive.
a=out/'see_through.py'
txt=a.read_text()
begin=txt.index('                for x in np.arange')
end=txt.index('                        d0 = h[3];',begin)
txt=txt[:begin]+"""                du = np.arange(U.min(), U.max(), STEP)
                dv = np.arange(V.min(), V.max(), STEP)
                origins = (u*du[:,None,None]+w*dv[:,None]+D*(s0.min()-.1)).reshape(-1,3)
                cast = tr.ray_cast
                towards = fn @ D > 0
                rays += len(origins)
                vec = Vector(D)
                for O in origins.tolist():
                        h = cast(O,vec)
                        if h[2] is None or not towards[h[2]]: continue
                        O = np.array(O)
"""+txt[end:]
a.write_text(txt)
if 'ready' in __import__('sys').argv:
    for name in ('energy.py','wax_probe.py'):
        a=out/name
        a.write_text(a.read_text().replace("pr/'export'","pr/'ready'").replace('/export/mm7_m430.glb','/ready/mm7_m430.glb'))
