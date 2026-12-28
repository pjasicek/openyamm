from pathlib import Path
import subprocess,re
P=Path(__file__).resolve().parents[1]
src='assets_dev/worlds/mm7/models/actors.yml'
raw=(P.parents[2]/src).read_text()
def new(match):
    return match[0].replace('mm7_m430_dagger.glb','mm7_m430_dagger_astra.glb').replace('impact: 0.862','impact: 0.600')
s=re.sub(r'- descriptor: Wight [ABC]\n  model: worlds/mm7/models/mm7_m430.glb[\s\S]*?node: Dagger',new,raw)
assert s.count('mm7_m430_dagger_astra.glb')==3
assert s.count('impact: 0.600')==raw.count('impact: 0.600')+6
assert sum(a!=b for a,b in zip(raw.splitlines(),s.splitlines(),strict=True))==9
dst=P/'work/cand/cooked/worlds/mm7/models/actors.yml'
dst.write_text(s)
d=subprocess.run(['diff','-u','--label','a/'+src,'--label','b/'+src,str(P.parents[2]/src),str(dst)],capture_output=True)
assert d.returncode==1 and d.stdout.count(b'\n- ')==9,d.stderr
(P/'ready/actors_rows.patch').write_bytes(d.stdout)
