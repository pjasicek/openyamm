"""bind.py: rows of the three wraiths against today's live actors.yml of the layer: new dagger, hit moment of the new clip -> work/cand and ready/actors_rows.patch"""
from pathlib import Path
import subprocess,re
P=Path(__file__).resolve().parents[1];src='assets_dev/engine/layers/rise_of_baa/actors.yml';raw=(P.parents[2]/src).read_text()
s,n=re.subn(r'- descriptor: BaaWraith [ABC]\n  model: engine/models/rob_wraith.glb[\s\S]*?node: Dagger',lambda m:m[0].replace('mm7_m430_dagger.glb','mm7_m430_dagger_astra.glb').replace('impact: 0.862','impact: 0.600'),raw)
assert n==3 and sum(a!=b for a,b in zip(raw.splitlines(),s.splitlines(),strict=True))==9
dst=P/'work/cand/cooked/engine/layers/rise_of_baa/actors.yml';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(s);d=subprocess.run(['diff','-u','--label','a/'+src,'--label','b/'+src,str(P.parents[2]/src),str(dst)],capture_output=True);assert d.returncode==1;(P/'ready/actors_rows.patch').write_bytes(d.stdout);print('rows patched')
