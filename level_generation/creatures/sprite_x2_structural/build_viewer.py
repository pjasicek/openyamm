#!/usr/bin/env python3
"""One page that plays native and x2 sprites side by side: after restore_x2.py.

    python build_viewer.py OUTPUT [TITLE [PAGE_FOLDER [family ...]]]      all restored families, into OUTPUT/page
"""
import base64, json, multiprocessing as mp, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from restore_x2 import COOKER, NATIVE, Family

TITLES = {"at": "Attack", "wa": "Walk", "dy": "Death", "fi": "Idle", "wi": "Hit", "st": "Stand", "bi": "Attack", "a": "Attack",
          "w": "Walk", "d": "Death", "f": "Idle", "n": "Hit", "s": "Stand", "x": "Shoot", "wk": "Walk", "de": "Death", "bt": "Attack", "ta": "Hit"}

WORDS = {"wal": "Walk", "wlk": "Walk", "fly": "Walk", "att": "Attack", "atk": "Attack", "bite": "Attack", "dyi": "Death",
         "die": "Death", "dth": "Death", "dead": "Death", "det": "Death", "1ho": "Walk", "1fl": "Walk", "wnc": "Hit", "ouch": "Hit", "fgt": "Idle", "fig": "Idle"}
NAMES = json.loads(Path(__file__).with_name("names.json").read_text())      # family -> monster, for the page only


def pages(root, manifest):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([COOKER, "--indices", root, t], check=True, stdout=subprocess.DEVNULL)
        return [np.fromfile(Path(t) / f"page-{i}.r8", np.uint8).reshape(p["size"][1], p["size"][0])
                for i, p in enumerate(manifest["pages"])]


def strips(job):
    name, out, page = job
    family = Family(name)
    new_root = out / "mount/engine/original_sprites/atlases" / name
    new = json.loads((new_root / "manifest.json").read_text())
    sheets = {1: (family.manifest, pages(NATIVE / name, family.manifest)), 2: (new, pages(new_root, new))}
    result, used, stacks, top = [], set(), {1: [], 2: []}, 0
    # walks from the front quarter and the side, attack and death from the front, whatever else is longest
    seqs = sorted((s for s in family.sequences() if len(s) > 2), key=lambda s: -len(s))
    order = {"0": 1, "1": 0, "2": 2}
    for s in sorted(seqs, key=lambda s: order.get(s[0][-1], 9)):
        action = s[0][:-2]
        views = sum(1 for a, _ in used if a == action)
        if views >= (2 if "w" in action[-2:] else 1) or len(result) == 6:
            continue
        used.add((action, s[0][-1]))
        boxes = [new["frames"][n]["crop_origin_px"] + new["frames"][n]["atlas_xywh"][2:] for n in s]
        x0 = int(np.floor(min(b[0] for b in boxes) / 2)) - 2
        y0 = int(np.floor(min(b[1] for b in boxes) / 2)) - 2
        w = int(np.ceil(max(b[0] + b[2] for b in boxes) / 2)) + 2 - x0
        h = int(np.ceil(max(b[1] + b[3] for b in boxes) / 2)) + 2 - y0
        for scale, (manifest, sheet) in sheets.items():
            strip = np.zeros((h * scale, w * scale * len(s)), np.uint8)
            for i, n in enumerate(s):
                f = manifest["frames"][n]
                x, y, fw, fh = f["atlas_xywh"]
                ox = int(round(f["crop_origin_px"][0] - x0 * scale)) + i * w * scale
                oy = int(round(f["crop_origin_px"][1] - y0 * scale))
                strip[oy:oy + fh, ox:ox + fw] = sheet[f["page"]][y:y + fh, x:x + fw]
            stacks[scale].append(strip)
        label = next((title for part, title in WORDS.items() if part in action[3 if len(action) > 5 else 1:]), None) \
            or next((TITLES[k] for k in (action[-2:], action[-1:]) if k in TITLES), action)
        side = {"0": "front", "1": "front quarter", "2": "side", "3": "back quarter", "4": "back"}.get(s[0][-1], "")
        result.append({"t": f"{label}, {side}" if side else label, "n": len(s), "w": w, "h": h, "y": top})
        top += h
    # one picture per creature and size: the actions below each other
    for scale, parts in stacks.items():
        sheet = np.zeros((sum(p.shape[0] for p in parts), max(p.shape[1] for p in parts)), np.uint8)
        y = 0
        for part in parts:
            sheet[y:y + part.shape[0], :part.shape[1]] = part
            y += part.shape[0]
        image = Image.fromarray(np.dstack([family.palettes[family.base][sheet], (sheet > 0) * np.uint8(255)]))
        options = {"lossless": True} if scale == 1 else {"quality": 88}
        image.save(page / f"img/{name}-{scale}.webp", method=4, **options)
    report = json.loads((out / "report" / f"{name}.json").read_text())
    return name, {"n": NAMES.get(name, name), "s": result, "r": [report["centre_shift_px"], report["stick_native"], report["stick_redraw"], report["stick_new"]]}


PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><style>
:root{--bg:#23262a;--panel:#2d3136;--ink:#eceae4;--dim:#a9aaa6;--line:#454a50;--on:#c8b26a}*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif;padding:20px 16px 40px}main{max-width:1500px;margin:auto}
h1{font-size:22px;margin:0 0 4px}p{margin:0 0 14px;color:var(--dim);max-width:75ch}.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}
button,select{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:5px;padding:5px 11px;cursor:pointer}
button[aria-pressed=true]{background:var(--on);color:#1d1d1a;border-color:var(--on)}:focus-visible{outline:2px solid var(--on);outline-offset:2px}
label{display:flex;gap:6px;align-items:center}.v{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px}
figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:6px;overflow:hidden}figcaption{padding:8px 12px}canvas{display:block;width:100%;height:min(68vh,760px);object-fit:contain;background:#59606a}
#m{font-variant-numeric:tabular-nums;color:var(--dim);margin-top:12px}</style></head><body><main><h1>__TITLE__</h1>
<p>Both panels show the same frame. Left and right arrow keys change the creature.</p>
<div class="bar"><button id="prev">Previous</button><select id="fam" aria-label="Creature"></select><button id="next">Next</button><span id="seq" class="bar" style="margin:0"></span></div>
<div class="bar"><button id="play" aria-pressed="true">Playing</button><button id="step">Next frame</button><label>Speed <input id="speed" type="range" min="2" max="14" value="8"></label><label><input id="guide" type="checkbox"> Guides</label><button id="zoom" aria-pressed="false">Zoom on top half</button></div>
<div class="v"><figure><canvas id="c0"></canvas><figcaption>Original</figcaption></figure><figure><canvas id="c1"></canvas><figcaption>New 2x</figcaption></figure></div><div id="m"></div></main>
<script>const D=__DATA__,K=Object.keys(D),$=i=>document.getElementById(i),I={};let k=0,q=0,f=0,play=true,last=0,zoom=false;
const L={};window.P={};const get=u=>{if(!I[u]){I[u]=new Image();I[u].onload=draw;const p=D[K[k]].p,go=()=>I[u].src=P[u];
if(!L[p]){L[p]=new Promise(ok=>{const s=document.createElement('script');s.src=`pack-${p}.js`;s.onload=ok;document.head.append(s)})}L[p].then(go)}return I[u]};K.forEach((n,i)=>$('fam').add(new Option(D[n].n,i)));
function pick(i){k=(i+K.length)%K.length;$('fam').value=k;q=f=0;const e=D[K[k]];$('seq').replaceChildren(...e.s.map((s,j)=>{const b=document.createElement('button');b.textContent=s.t;b.setAttribute('aria-pressed',j===0);b.onclick=()=>{q=j;f=0;[...$('seq').children].forEach((o,z)=>o.setAttribute('aria-pressed',z===j));draw()};return b}));
$('m').textContent=`Largest shift of the figure's centre: ${e.r[0]} original pixels. Detail staying on the body: original ${e.r[1]}, old redraw ${e.r[2]}, new ${e.r[3]}.`;draw()}
$('fam').onchange=e=>pick(+e.target.value);$('prev').onclick=()=>pick(k-1);$('next').onclick=()=>pick(k+1);
addEventListener('keydown',e=>{if(e.target.matches('input,select'))return;if(e.key==='ArrowRight')pick(k+1);if(e.key==='ArrowLeft')pick(k-1)});
$('play').onclick=()=>{play=!play;$('play').textContent=play?'Playing':'Paused';$('play').setAttribute('aria-pressed',play)};$('step').onclick=()=>{if(play)$('play').click();f++;draw()};
$('guide').onchange=()=>draw();$('zoom').onclick=()=>{zoom=!zoom;$('zoom').setAttribute('aria-pressed',zoom);draw()};
function draw(){const s=D[K[k]].s[q];if(!s)return;const n=f%s.n,x=zoom?s.w*.2:0,w=zoom?s.w*.6:s.w,h=zoom?s.h*.5:s.h;[1,2].forEach((z,i)=>{const c=$('c'+i),g=c.getContext('2d'),m=get(`${K[k]}-${z}`);c.width=1000;c.height=Math.round(1000*h/w);g.imageSmoothingEnabled=false;if(m.complete&&m.naturalWidth)g.drawImage(m,(n*s.w+x)*z,s.y*z,w*z,h*z,0,0,c.width,c.height);
if($('guide').checked){g.strokeStyle='#ffd84acc';g.lineWidth=2;for(let v=1;v<6;v++){g.beginPath();g.moveTo(c.width*v/6,0);g.lineTo(c.width*v/6,c.height);g.moveTo(0,c.height*v/6);g.lineTo(c.width,c.height*v/6);g.stroke()}}})}
function tick(t){if(play&&t-last>1000/$('speed').value){last=t;f++;draw()}requestAnimationFrame(tick)}if(matchMedia('(prefers-reduced-motion: reduce)').matches)$('play').click();pick(Math.max(0,K.indexOf('mm6_gob')));requestAnimationFrame(tick)</script></body></html>"""


def main():
    out = Path(sys.argv[1])
    title = sys.argv[2] if len(sys.argv) > 2 else "Original sprites at 2x"
    page = out / (sys.argv[3] if len(sys.argv) > 3 else "page")
    (page / "img").mkdir(parents=True, exist_ok=True)
    names = sys.argv[4:] or sorted(p.stem for p in (out / "report").glob("*.json"))
    with mp.get_context("fork").Pool(8) as pool:
        data = dict(sorted(pool.imap(strips, [(n, out, page) for n in names]), key=lambda x: x[1]["n"]))
    # the pictures in a few scripts, a handful of creatures each, loaded when first shown
    order = list(data)
    for number, first in enumerate(range(0, len(order), 5)):
        pack = {}
        for name in order[first:first + 5]:
            data[name]["p"] = number
            for scale in (1, 2):
                picture = page / f"img/{name}-{scale}.webp"
                pack[f"{name}-{scale}"] = "data:image/webp;base64," + base64.b64encode(picture.read_bytes()).decode()
                picture.unlink()
        (page / f"pack-{number}.js").write_text(f"Object.assign(window.P,{json.dumps(pack)})")
    (page / "img").rmdir()
    (page / "index.html").write_text(PAGE.replace("__TITLE__", title).replace("__DATA__", json.dumps(data)))
    size = sum(p.stat().st_size for p in page.rglob("*") if p.is_file())
    print(len(data), "creatures", len(list(page.iterdir())), "files", round(size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
