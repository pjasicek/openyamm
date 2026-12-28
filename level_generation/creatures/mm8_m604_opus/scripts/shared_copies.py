"""Copies the shared motion tools into work/tools/ with this model's names (they carry other models' joints and paths); nothing shared is changed."""
from pathlib import Path
C = Path(__file__).resolve().parents[2]; P = C / 'mm8_m604_opus'; T = P / 'work/tools'; T.mkdir(exist_ok=True); MT, AR = C / 'opus_wave/motion_trace', C / 'opus_wave/attack_review'
def cp(src, name, *subs):
    s = src.read_text()
    for a, b in subs: assert a in s, (name, a); s = s.replace(a, b)
    (T / name).write_text(s)
cp(MT / 'fk.py', 'fk.py'); cp(MT / 'toe_drag.py', 'toe_drag.py'); cp(AR / 'energy.py', 'energy.py')
cp(MT / 'scan.py', 'scan.py', ("('Skirt','Front','Lock',", "('Mantle','Loin','Skirt','Front','Lock',"))
cp(MT / 'cloth_motion.py', 'cloth_motion.py', ("if (m.get('extras') or {}).get('openyamm_lods')", "if m['name']=='EtherKnight'"), ("report('mm7_m174'", "0 and report('mm7_m174'"), ("report('mm6_mfp'", "0 and report('mm6_mfp'"))
cp(MT / 'robe_wobble.py', 'robe_wobble.py', ('/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/motion_trace', str(T)), ("(('robe','Skirt'),('front cloth','Front'),('locks','Lock'))", "(('mantle','B_Mantle'),('front strip','B_LoinF'),('back strip','B_LoinB'))"), ("'B_Pelvis' if pre!='Lock' else 'B_Spine2'", "'B_Pelvis' if 'Loin' in pre else 'B_Spine1'"))
cp(MT / 'arm_spin.py', 'arm_spin.py', ("[('new',None),('old',old)]", "[('new',str(__import__('pathlib').Path(__file__).resolve().parents[2]/'export/mm8_m604.glb')),('old',old)]"), ('mm6/models/mm6_dwa1.glb', 'mm8/models/mm8_m604.glb'), ('range(12,26)', 'range(20,46)'))
cp(AR / 'trace.py', 'trace.py', ("ROOT / f'assets_source/worlds/{w}/models'", "Path(w)"), ("parents[4]", "parents[1]"))
cp(AR / 'arm_in_body.py', 'arm_in_body.py', ("'mm8_m460_opus','mm8_m460.glb','mm8_m460_staff_opus.glb','R',imp,clip,'Staff'", "'mm8_m604_opus','mm8_m604.glb','mm8_m604_sword_opus.glb','R',imp,clip,'Sword'"), ("nm['Staff']", "nm['Sword']"), ("B_Spine2'", "B_Spine1'"))
print('copied')
