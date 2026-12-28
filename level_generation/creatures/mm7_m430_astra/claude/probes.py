"""Private copies of the gate scripts, pointed at the Claude candidate (work/claude/clay.glb or ready/). probes.py <glb>. -> work/claude/probes/"""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[1];S=P/'scripts';D=P/'work/claude/probes';D.mkdir(parents=True,exist_ok=True);glb=sys.argv[1]
R="Path(__file__).resolve().parents[1]"
for f in ('pose.py','contacts.py','fk.py','bvh.py','retouch.py','measures.py','motion.py','export.py','roots.py','wrists.py'):
    t=(S/f).read_text().replace(R,f"Path({str(P)!r})").replace("head='Skull Socket","head='Skull Teeth Socket")
    if f=='pose.py':t=t.replace("P/'export/mm7_m430.glb'",f"{glb!r}").replace("P/'export/mm7_m430_dagger_astra.glb'","P/'work/claude/dagger_labels.glb'").replace("B=P/('review/stopB2' if final else 'review/stopB')","B=P/'review/claude/boards'")
    if f=='contacts.py':t=t.replace("LTails'","LTails LFray'").replace("RTails'","RTails RFray'").replace("('cord','Ends','Skirt')","('cord','Ends Tuft','Skirt')").replace("weapon='Blade Blood Guard Pommel Haft'","weapon='Blade Blood Guard Pommel Haft'")
    if f=='bvh.py':t=t.replace("D = Path(__file__).resolve().parent; P = D.parent",f"D = Path({str(S)!r}); P = D.parent")
    (D/f).write_text(t)
t=(S/'fast.py').read_text().replace("H_ = Path(__file__).resolve().parent",f"H_ = Path({str(S)!r})");(D/'fast.py').write_text(t)
for f in ('see_through.py','check_glb.py','look_check.py','gait_gate.py','scan.py','energy.py','arm_in_body.py','stride.py','arm_spin.py','motion_energy.py','cloth_motion.py','robe_wobble.py','wax_probe.py','check_winding.py'):
    (D/f).write_text((P/'work/probes'/f).read_text().replace(str(P/'work/probes'),str(D)).replace(str(P/'ready/mm7_m430.glb'),glb))
print('probes for',glb)
