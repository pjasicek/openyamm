"""report_shots.py: the pictures for the lead from viewer_cand/ (textured, plain light): original | installed | candidate. Writes review/stance_*.png. Runs node viewer_cand/shots.mjs twice (once per pair)."""
import json, subprocess, sys; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp/shots'; T.mkdir(exist_ok=True); F = ImageFont.truetype('DejaVuSans.ttf', 20)
S = {   # sheet: role, times (s; the original's clips have their own length: a share of the loop there), camera az, el, x, y, z, size
 'stance_walk_front': ('walking', [0, .25, .5, .75], (0, 4, 0, .53, 0, 1.22)), 'stance_walk_side': ('walking', [0, .25, .5, .75], (90, 4, 0, .53, 0, 1.22)), 'stance_stand_front': ('standing', [.3], (0, 4, 0, .53, 0, 1.22)),
 'stance_run_front': ('run', [0, .2, .4, .6], (0, 4, 0, .53, 0, 1.22)), 'stance_run_side': ('run', [0, .2, .4, .6], (90, 4, 0, .53, 0, 1.3)), 'stance_sprint_front': ('sprint', [0, .17, .33, .5], (0, 4, 0, .53, 0, 1.22)),
 'stance_attack_user': ('attack_melee', [.6, .7, .8, .9, 1.0, 1.2], (78, 4, 0, .50, .1, 1.15)), 'stance_attack_belt': ('attack_melee', [.6, .7, .8, .9, 1.0, 1.2], (78, 4, 0, .50, .06, .46)), 'stance_attack_three': ('attack_melee', [.6, .8, 1.0, 1.2], (-40, 6, 0, .50, .08, .55)), 'stance_attack_below': ('attack_melee', [.6, .8, 1.0, 1.2], (35, -22, 0, .50, .08, .55))}
only = sys.argv[1:]; S = {k: v for k, v in S.items() if not only or k in only}; W, H = 1500, 1000
def shoot(i):
    J = {i: [['x', "viewer.click('views','front')"]] + [[f'{k}_{n}', f"viewer.selectRole('{r}'); viewer.setTime({t}); viewer.cam({','.join(map(str, c))}); document.querySelectorAll('.tag').forEach(e => e.hidden = true)"] for k, (r, ts, c) in S.items() for n, t in enumerate(ts)]}
    f = T / f'{i}.json'; f.write_text(json.dumps(J)); r = subprocess.run(['node', str(P / 'viewer_cand/shots.mjs'), str(T), i, f'{W}x{H}', str(f)], capture_output=True, text=True, env={**__import__('os').environ, 'TMPDIR': '/tmp/claude-1000/s/628210365453/scratchpad'}); print(i, r.stdout[-300:], r.stderr[-300:]); return r.returncode
with ThreadPoolExecutor(2) as x: list(x.map(shoot, ('original', 'installed')))
def halves(i, k, n):
    a = Image.open(T / f'{i}_{k}_{n}.png').convert('RGB'); px = BOX; w = (px[2] - px[0]) // 2; return a.crop((px[0], px[1], px[0] + w - 4, px[3])), a.crop((px[0] + w, px[1], px[2], px[3]))
BOX = json.loads((T / 'box.json').read_text()) if (T / 'box.json').exists() else [263, 50, 1479, 784]
for k, (r, ts, c) in S.items():
    rows = [[], [], []]
    for n, t in enumerate(ts):
        o, new = halves('original', k, n); i, _ = halves('installed', k, n)
        for q, (im, l) in enumerate(((o, 'original'), (i, 'installed'), (new, 'candidate'))):
            w = im.width; m = min(w, im.height); im = im.crop(((w - m) // 2, 0, (w + m) // 2, im.height)); ImageDraw.Draw(im).text((8, 8), f'{l}  {t:.2f} s', font=F, fill='white', stroke_width=2, stroke_fill='black'); rows[q].append(im)
    if len(ts) == 1: rows = [[x[0] for x in rows]]
    w, h = rows[0][0].size; s = Image.new('RGB', (w * len(rows[0]), h * len(rows)));
    for y, x in enumerate(rows): [s.paste(im, (j * w, y * h)) for j, im in enumerate(x)]
    s.save(P / f'review/{k}.png'); print(P / f'review/{k}.png', s.size)
