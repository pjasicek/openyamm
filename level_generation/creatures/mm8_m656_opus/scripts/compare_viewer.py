"""Viewer page and film sheets for the motion repair: installed model on the left, candidate on the right (needs the review server on 8912, which serves the repository).
compare_viewer.py page [old glb under work/]                                   -> work/attack_fix/viewer/index.html (copy of the wave's viewer with its own data; the installed GLB is work/before_attack_fix/mm8_m656.glb)
compare_viewer.py sheet <out.png> <role> <frames a,b or a-b/step> <views front,side,quarter> [cols=8] [h=420] [box=x0,y0,x1,y1] [sides=old,new] [skin=mercenary_b] [focus=legs] [before=label]"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
P = Path(__file__).resolve().parents[1]; V = P / 'work/attack_fix/viewer'; W = P.parent / 'opus_wave/viewer'; UP = '../../../../../../'
def page(old_glb='before_attack_fix/mm8_m656.glb'):
    V.mkdir(parents=True, exist_ok=True); t = (W / 'data_batch2.js').read_text(); roles = re.search(r'export const ROLES = .*?;\n', t).group(0); D = json.loads(t[t.index('export const DATA = ') + 20:].rstrip().rstrip(';')); e = next(d for d in D if d['id'] == 'mm8_m656'); fix = lambda u: re.sub(r'^(\.\./)+', UP, u); new = json.loads(json.dumps(e['new'])); [a.update(url=fix(a['url'])) for a in new['attachments']]; old = json.loads(json.dumps(new))
    old['url'] = UP + 'level_generation/creatures/mm8_m656_opus/work/' + old_glb; old['impact'] = {k: .63 for k in old['impact']}; new['url'] = UP + 'level_generation/creatures/mm8_m656_opus/work/attack_fix/mm8_m656.glb'; new['impact'] = {k: .60 for k in new['impact']}; e.update(old=old, new=new, pictures=[], look='Installed on the left, repaired motion on the right. Same model, only the movements differ.'); (V / 'data.js').write_text(roles + 'export const DATA = ' + json.dumps([e], indent=1) + ';\n')
    js = (W / 'viewer.js').read_text().replace("'openyamm:opus_wave:verdicts'", "'openyamm:mm8_m656:attack_fix'")
    for a, b in (('height * 0.52, 0);', 'height * 0.66, 0);'), ('size = height * 1.25;', 'size = height * 1.56;'), ("feet: 'Feet'}", "feet: 'Feet', legs: 'Legs'}"), ("  const rect = $('stage')", "  if (focus === 'legs') { target.y = height * 0.19; size = height * 0.62; }\n  const rect = $('stage')")): assert a in js; js = js.replace(a, b)      # room for the raised sword
    (V / 'viewer.js').write_text(js); (V / 'index.html').write_text((W / 'index.html').read_text().replace('../../mm6_goblin/', '../../../../mm6_goblin/')); (V / 'shots.mjs').write_text((W / 'shots.mjs').read_text().replace('creatures/opus_wave/viewer/', 'creatures/mm8_m656_opus/work/attack_fix/viewer/')); print('PAGE http://127.0.0.1:8912/level_generation/creatures/mm8_m656_opus/work/attack_fix/viewer/index.html')
def sheet(out, role, frames, views, cols=8, h=420, box='530,46,1190,730', sides='old,new', skin='', focus='', before='installed'):
    from PIL import Image, ImageDraw
    if '-' in frames: r, *s = frames.split('/'); a, b = r.split('-'); fr = list(range(int(a), int(b) + 1, int(s[0]) if s else 1))
    else: fr = [int(x) for x in frames.split(',')]
    views, sides = views.split(','), sides.split(','); box = tuple(int(x) for x in str(box).split(',')); jobs = []
    with tempfile.TemporaryDirectory() as d:
        for s in sides:
            for v in views:
                items = [['setup', f"viewer.click('modes','{s}');" + (f"viewer.click('tiers','{skin}');" if skin else '') + f"viewer.selectRole('{role}'); viewer.click('views','{v}');" + (f"viewer.click('focus','{focus}');" if focus else '')]] + [[f'{s}_{v}_{f:03d}', f"viewer.setTime({f / 30 + 1e-5:.5f})"] for f in fr]; c = Path(d, f'{s}_{v}.json'); c.write_text(json.dumps({'mm8_m656': items})); jobs.append(subprocess.Popen(['node', str(V / 'shots.mjs'), d, 'mm8_m656', '1500x950', str(c)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={k: x for k, x in os.environ.items() if k != 'SET'}))
        for j in jobs: o = j.communicate(timeout=290)[0]; 'errors 0' in o or print(o[-600:])
        W_ = round((box[2] - box[0]) * int(h) / (box[3] - box[1])); cols = int(cols); rows = []
        for v in views:
            for k in range(0, len(fr), cols):
                for s in sides:
                    row = Image.new('RGB', (W_ * cols, int(h)), (90, 92, 96))
                    for x, f in enumerate(fr[k:k + cols]): im = Image.open(Path(d, f'mm8_m656_{s}_{v}_{f:03d}.png')).convert('RGB').crop(box).resize((W_, int(h)), 1); ImageDraw.Draw(im).text((6, 6), f'{dict(old=before, new="new")[s]}  frame {f}  {f / 30:.2f} s', fill=(255, 255, 0)); row.paste(im, (x * W_, 0))
                    rows.append(row)
    S = Image.new('RGB', (W_ * cols, int(h) * len(rows))); [S.paste(r, (0, i * int(h))) for i, r in enumerate(rows)]; Path(out).parent.mkdir(parents=True, exist_ok=True); S.save(out); print('SHEET', out, S.size)
if __name__ == '__main__': page(*sys.argv[2:]) if sys.argv[1] == 'page' else sheet(*[a for a in sys.argv[2:] if '=' not in a], **dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a))
