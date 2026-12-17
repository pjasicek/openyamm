"""Write viewer.html: the girle review page (masters, 56 portraits, doll, bench results). Run from this folder."""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
verify = json.loads((HERE / 'girle/verification.json').read_text())['slots']
bench = json.loads((HERE / 'review/bench.json').read_text())
build = json.loads((HERE / 'doll/girle/build.json').read_text())
counts = {}
for slot in verify.values():
    counts[slot['status']] = counts.get(slot['status'], 0) + 1

slots = [dict(n=int(k), m=v['meaning'], s=v['status'], u='; '.join(v['used_for'])) for k, v in sorted(verify.items())]
bench_rows = ''.join(
    f'<tr><td>{html.escape(pose)}</td><td>{html.escape(bench["donor_girla"][pose].split(" · ")[0])}</td>'
    f'<td>{html.escape(text.split(" · ")[0])}</td><td>{html.escape(" · ".join(text.split(" · ")[1:]))}</td></tr>'
    for pose, text in bench['girle'].items())
status_line = ', '.join(f'{counts.get(k, 0)} {k}' for k in ('pass', 'check', 'template', 'mismatch'))

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MM6 NPC 157 as a player character</title>
<meta name="claude:search" content="Review page for a new Might and Magic VI style player character made from a townsfolk portrait: HD masters, all 56 portrait expression frames with their game uses, the paperdoll in every equipment state and the fitting bench results. A dark stone and gold gallery with a frame grid you can filter and play.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#efe7d6,#16120e);--panel:light-dark(#e2d6bd,#231c15);--ink:light-dark(#22190f,#efe4cf);--mute:light-dark(#5d4c36,#b5a385);--gold:light-dark(#8a5a00,#e0b354);--line:light-dark(#c9b893,#3a2f22)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Source Sans 3",system-ui,sans-serif;overflow-x:clip}
h1,h2{font-family:Cinzel,Georgia,serif;line-height:1.05;margin:0 0 .4em}
h1{font-size:clamp(32px,5vw,50px)}h2{font-size:clamp(24px,3vw,32px);margin-top:1.6em}
main{max-width:1240px;margin:0 auto;padding:24px 16px 64px}
p{max-width:70ch}.mute{color:var(--mute)}b{color:var(--gold)}
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:24px;align-items:center;background:#0d0a07;color:#efe4cf;margin:-24px -16px 0;padding:32px 16px}
.hero .wrap{max-width:1240px;margin:0 auto;display:contents}
.hero img{width:100%;height:auto;display:block}
.hero .pics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;align-items:end}
.hero p{color:#cdbb98}.hero b{color:#e0b354}
.figs{display:flex;flex-wrap:wrap;gap:12px 28px;margin:16px 0}.figs div{font-size:14px;color:#cdbb98}.figs strong{display:block;font:700 30px/1.1 Cinzel,serif;color:#e0b354}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
figure{margin:0;background:var(--panel);border:1px solid var(--line);padding:10px}
figure img{width:100%;height:auto;display:block;background:#3c3a36}
figcaption{font-size:14px;color:var(--mute);margin-top:6px}
.controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0 14px}
select,button{font:inherit;font-size:16px;min-height:44px;padding:6px 12px;background:var(--panel);color:var(--ink);border:1px solid var(--line)}
button:focus-visible,select:focus-visible{outline:3px solid var(--gold)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:8px}
.cell{background:var(--bg);border:1px solid var(--line);padding:4px;cursor:pointer;text-align:left}
.cell img{width:100%;aspect-ratio:118/158;display:block}
.cell span{display:block;font-size:13px;line-height:1.25;color:var(--mute)}
.cell[data-s=mismatch]{border-color:#c0392b}.cell[data-s=check]{border-color:var(--line)}
.dark .cell{background:#1b1712}.grey .cell{background:#5a5a5e}
.big{display:grid;grid-template-columns:auto minmax(0,1fr);gap:16px;align-items:center;margin-top:16px;background:var(--panel);padding:12px;border:1px solid var(--line)}
.big img{width:236px;height:316px;background:#3c3a36}
.scroll{overflow-x:auto}
.wide img{min-width:900px}
table{border-collapse:collapse;width:100%;font-size:15px}td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left}
@media(max-width:800px){.hero{grid-template-columns:1fr}.big{grid-template-columns:1fr}.big img{width:177px;height:237px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body><main>
<section class="hero"><div class="wrap">
<div>
<h1>Heather Mitchell joins the party</h1>
<p>MM6 NPC portrait 157 (the Kriegspire negotiator) rebuilt as a full player character in the MM6 women's style: HD masters from Codex, all <b>56 portrait frames</b> on MM6 <b>girla</b>'s acting, and a complete <b>female paperdoll</b> on girla's geometry. Working prefix <b>girle</b>, the next MM6 woman after girla–girld. Nothing is installed yet.</p>
<div class="figs">
<div><strong>56 / 56</strong>frames, no clipping</div>
<div><strong>__MISMATCH__</strong>verify mismatches (originals 5–12)</div>
<div><strong>__BENCH__</strong>bench match, same as girla</div>
<div><strong>7</strong>doll layers</div>
</div></div>
<div class="pics">
<img src="refs/npc0157_hd.png" alt="HD restoration of MM6 NPC portrait 157">
<img src="masters/master_face.png" alt="HD face master">
<img src="doll/girle/pose_a.png" alt="HD doll master, pose A">
</div></div></section>

<h2>HD masters</h2>
<p class="mute">Codex image generation from the HD restoration of the native portrait. The face master sets identity for both portrait sheets; the doll master is the paperdoll painted on MM6 girla's exact pose and outline.</p>
<div class="row">
<figure><img src="refs/npc0157_hd.png" alt=""><figcaption>Identity source: HD restoration of npc0157</figcaption></figure>
<figure><img src="masters/master_face.png" alt=""><figcaption>Face master, 1024 × 1536, transparent oval</figcaption></figure>
<figure><img src="doll/girle/pose_a.png" alt=""><figcaption>Doll master (pose A, head repainted from the HD master): cream linen bodice, tan laced corset, plum trousers, brown boots</figcaption></figure>
<figure><img src="masters/attempt1/master_face.png" alt=""><figcaption>Superseded first master, from the soft 126 × 146 bitmap</figcaption></figure>
</div>

<h2>The 56 portrait frames</h2>
<p class="mute">Template MM6 girla, one head scale for every frame. Click a frame to see it large with what the game uses it for; Play runs the frames in order.</p>
<div class="controls">
<label>Show <select id="filter"><option value="all">all frames</option><option value="mismatch">verify mismatches</option><option value="check">verify checks</option><option value="pass">passes</option></select></label>
<label>Backdrop <select id="bg"><option value="dark">dark HUD</option><option value="grey">grey</option></select></label>
<button id="play" type="button">Play</button>
</div>
<div id="grid" class="grid dark"></div>
<div class="big"><img id="bigimg" src="girle/frames/girle01.png" alt="Selected frame"><div><h3 id="bigt" style="margin:0"></h3><p id="bigm"></p><p id="bigu" class="mute"></p></div></div>
<p class="mute">Verify against 43 MM6–MM8 families: __STATUS__. Both mismatches (41, 55) follow girla's own acting.</p>

<h2>Beside the MM6 women</h2>
<div class="row">
<figure><img src="girle/lineup.png" alt="Lineup with girla, girlb, girlc and girld"><figcaption>Frames 1, 2, 8, 12, 23, 40, 54 beside girla–girld</figcaption></figure>
<figure><img src="girle/comparison_A.png" alt=""><figcaption>Sheet A: template girla | new on grey | new on dark</figcaption></figure>
<figure><img src="girle/comparison_B.png" alt=""><figcaption>Sheet B</figcaption></figure>
</div>

<h2>The paperdoll in every equipment state</h2>
<p class="mute">Top: donor girla. Bottom: the new doll. Every layer keeps the donor's exact alpha, so every armour, helm, boot, cloak, belt, shield and weapon of doll type 1 fits as on girla.</p>
<div class="scroll wide"><img src="review/girle_states_half.png" alt="Donor and new doll in 11 equipment states"></div>

<h2>Fitting bench (oyeditor.jasicek.net/paperdoll, local build)</h2>
<p class="mute">Example "Human female · pc02". The donor's own layers set the baseline.</p>
<div class="scroll"><table><thead><tr><th>Hands</th><th>girla (donor)</th><th>girle</th><th>girle detail</th></tr></thead><tbody>__BENCH_ROWS__</tbody></table></div>
<div class="row" style="margin-top:16px">
<figure><img src="review/bench_girle_assembly.png" alt=""><figcaption>Bench: assembly</figcaption></figure>
<figure><img src="review/bench_girle_differences.png" alt=""><figcaption>Bench: differences</figcaption></figure>
<figure><img src="review/bench_girle_plate.png" alt=""><figcaption>Bench: plate, helm, cloak, belt, boots</figcaption></figure>
<figure><img src="review/bench_portraits.png" alt=""><figcaption>Bench: PC portraits tab with all 56 frames</figcaption></figure>
</div>
</main>
<script>
{
const slots = __SLOTS__;
const grid = document.getElementById('grid'), filter = document.getElementById('filter');
const big = document.getElementById('bigimg'), t = document.getElementById('bigt'), m = document.getElementById('bigm'), u = document.getElementById('bigu');
const pad = n => String(n).padStart(2, '0');
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
function show(s) {
  big.src = 'girle/frames/girle' + pad(s.n) + '.png';
  t.textContent = 'Frame ' + pad(s.n) + ' · ' + s.s;
  m.textContent = s.m;
  u.textContent = 'Game uses: ' + s.u;
}
function draw() {
  const f = filter.value;
  grid.innerHTML = slots.filter(s => f === 'all' || s.s === f).map(s =>
    `<button class="cell" type="button" data-n="${s.n}" data-s="${esc(s.s)}"><img loading="lazy" src="girle/frames/girle${pad(s.n)}.png" alt=""><span>${pad(s.n)} ${esc(s.m)}</span></button>`).join('');
}
grid.addEventListener('click', e => { const b = e.target.closest('.cell'); if (b) show(slots[b.dataset.n - 1]); });
filter.addEventListener('change', draw);
document.getElementById('bg').addEventListener('change', e => { grid.className = 'grid ' + e.target.value; });
let timer = null, i = 0;
document.getElementById('play').addEventListener('click', e => {
  if (timer) { clearInterval(timer); timer = null; e.target.textContent = 'Play'; return; }
  e.target.textContent = 'Stop';
  timer = setInterval(() => { show(slots[i]); i = (i + 1) % slots.length; }, 350);
});
draw(); show(slots[0]);
}
</script></body></html>
"""

page = (PAGE.replace('__SLOTS__', json.dumps(slots))
        .replace('__BENCH_ROWS__', bench_rows)
        .replace('__STATUS__', html.escape(status_line))
        .replace('__MISMATCH__', str(counts.get('mismatch', 0)))
        .replace('__BENCH__', bench['girle']['empty_hand/left'].split('%')[0] + '%'))
(HERE / 'viewer.html').write_text(page)
print('wrote viewer.html', status_line)
