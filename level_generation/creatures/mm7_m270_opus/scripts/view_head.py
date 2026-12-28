"""view_head.py <out dir> <name>=<glb>[@lod] .. [view=front,quarter] [tiers=0,1,2] [focus=head] [size=1500x1200]: the lead's viewer (own copy in work/viewer, same light) on any file of the body: one shot per file, view and tier -> <out>/<name>_<view><tier>.png. old = the installed model."""
import json, subprocess, sys, re, os; from pathlib import Path
P = Path(__file__).resolve().parents[1]; V = P / 'work/viewer'; W = P.parent / 'opus_wave/viewer'; R = P.parents[2]; out = Path(sys.argv[1]).resolve(); o = {k: v for k, v in (a.split('=', 1) for a in sys.argv[2:])}; OPT = {k: o.pop(k, d) for k, d in (('view', 'front'), ('tiers', '0,1,2'), ('focus', 'head'), ('size', '1500x1200'), ('time', '0.3'), ('clip', ''))}
V.mkdir(exist_ok=True)
for n in ('index.html', 'viewer.js', 'shots.mjs'):
    s = (W / n).read_text(); s = s.replace('/opus_wave/viewer/index.html', '/mm7_m270_opus/work/viewer/index.html').replace('"../../', '"../../../').replace("'../../", "'../../../"); (V / n).write_text(s)
s = (W / 'data_leadg.js').read_text(); i = s.index('"id": "mm7_m270"'); a = s.rindex('{', 0, i); d, e = json.JSONDecoder().raw_decode(s[a:]); up = '../../../../../'; roles = next(x for x in s.splitlines() if x.startswith('export const ROLES')); js = []; shots = {}
for n, f in o.items():
    f, _, l = f.partition('@'); x = json.loads(json.dumps(d).replace('../../../../', up)); x['id'] = f'm270_{n}'
    if f != 'old': x['new']['url'] = up + str(Path(f).resolve().relative_to(R))
    js.append(x); c = lambda t: f"[...document.querySelectorAll('button')].filter(b=>['1','2','3'].includes(b.textContent)&&b.closest('.set')?.textContent.startsWith('Colours'))[{t}].click();"
    shots[x['id']] = [[f'{v}{t}', f"viewer.click('modes','{'old' if f == 'old' else 'new'}'); " + (f"viewer.click('lods',{l}); " if l else '') + f"viewer.setTime({OPT['time']}); viewer.click('views','{v}'); viewer.click('focus','{OPT['focus']}'); {c(t)}"] for v in OPT['view'].split(',') for t in OPT['tiers'].split(',')]
(V / 'data_leadg.js').write_text('export const DATA = ' + json.dumps(js) + ';\n' + roles); (V / 'shots.json').write_text(json.dumps(shots)); out.mkdir(parents=True, exist_ok=True)
r = subprocess.run(['timeout', '280', 'node', str(V / 'shots.mjs'), str(out), ','.join(shots), OPT['size'], str(V / 'shots.json')], env={**os.environ, 'SET': 'leadg'}, capture_output=True, text=True); print(r.stdout[-600:], r.stderr[-600:])
