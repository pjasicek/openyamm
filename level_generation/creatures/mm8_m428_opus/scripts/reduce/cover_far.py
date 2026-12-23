"""cover_far.py -- <in.glb> <out.glb> LOD2:<most triangles>:<least hits> LOD3:...: turned copies of the open back faces that most see-through rays meet, after mm6_arc1_opus/scripts/cover.py (its `find` step first, per level). Other levels stay."""
import json, sys; from pathlib import Path
P = next(p for p in Path(__file__).resolve().parents if (p / 'opus_wave').is_dir()); src, out, *lv = sys.argv[sys.argv.index('--') + 1:]; cap = {}; hits = {}
for x in lv: k, a, b = x.split(':'); cap[k] = int(a); hits[k] = int(b)
geo = json.loads(Path(f'{src}.{lv[0].split(":")[0]}.json').read_text())['geo']
for k in ('LOD0', 'LOD1', 'LOD2', 'LOD3'):
    if k not in cap: Path(f'{src}.{k}.json').write_text(json.dumps(dict(geo=geo, hit=[]))); cap[k] = 0; hits[k] = 9
s = (P / 'mm6_arc1_opus/scripts/cover.py').read_text(); a, b = "dict(LOD1=6480, LOD2=3500, LOD3=2000)[lod]", "dict(LOD0=2, LOD1=3, LOD2=3, LOD3=3)[lod]"; assert s.count(a) == 1 and s.count(b) == 1
sys.argv = ['cover.py', '--', src, out]; exec(compile(s.replace(a, f'{cap!r}[lod]').replace(b, f'{hits!r}[lod]'), 'cover.py', 'exec'), dict(__name__='__main__', __file__=str(P / 'mm6_arc1_opus/scripts/cover.py')))
