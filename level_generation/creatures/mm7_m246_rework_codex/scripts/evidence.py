"""Publish existing review evidence without copying models, videos or source art."""
from pathlib import Path
import json
p=Path(__file__).resolve().parents[1]/'review'
sha=json.loads((p/'summary.json').read_text())['after']['sha256']
html=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A12 · MM7 Goblin review</title><style>
*{box-sizing:border-box}body{margin:0 auto;padding:24px;max-width:1280px;background:#1a1e21;color:#eee;font:16px/1.5 system-ui,sans-serif}
h1,h2,h3{line-height:1.2}h2{border-top:1px solid #495355;padding-top:1em}p{max-width:90ch}a{color:#92d8cb}small,figcaption{color:#c3cac9}
figure{margin:0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:16px}
img,video{display:block;width:100%;height:auto}.thumb{height:245px;object-fit:cover;object-position:top}nav{display:flex;gap:15px;flex-wrap:wrap}
code{overflow-wrap:anywhere}details{margin:.5em 0}article{background:#242a2d;padding:12px}summary{cursor:pointer}</style>
<h1>MM7 Goblin, Hobgoblin and Goblin Lord</h1>
<p><strong>Private candidate — hold.</strong> The overhead chop and the fall improved. The chase, right wrist and guard still fail acceptance.</p>
<nav><a href="viewer/?t=.15&role=standing#mm7_m246">Open synchronized 3D comparison</a><a href="../REPORT.md">Decision</a><a href="../README.md">Handoff and reproduction</a><a href="MEASUREMENTS.md">Measurement tables</a><a href="INSPECTION.md">Visual review</a><a href="checksums.json">Checksums</a></nav>''',
f'<p><small>Candidate source <code>{sha}</code></small></p>']
def link(url,title):return f'<a href="{url}">{title}</a>'
def fig(url,title):
    return f'<figure><a href="{url}"><img class="thumb" loading="lazy" src="{url}" alt="{title}"></a><figcaption>{title}</figcaption></figure>'
html.append('<h2>Three-tier pose comparison</h2><p>The native column uses the original indexed frame at the descriptor’s phase and the nearest available azimuth. The other columns share a 3D camera, phase and lighting. Each sheet includes both attack preparations, the 1.1 s impact, fall, corpse, crest, face and right grip.</p><div class="grid">')
for id,n in [(271,'Goblin · palette 247'),(272,'Hobgoblin · palette 248'),(273,'Goblin Lord · palette 249')]:html.append(fig(f'tier-{id}.jpg',n))
html.append('</div><h2>In-game cameras</h2><p>Emerald Island and the Dragon’s Lair each contain all three actual bound actors. The attack and fall recordings use a fixed 60 Hz simulation. The frames at 0.900, 1.100 and 0.933 s show the raised sword, impact and fall. The recorded file begins in the same game step as the clip cue. Frame alignment has one render step of uncertainty.</p>')
for place,label in [('out','Emerald Island'),('in','Dragon’s Lair')]:
    html.append('<h3>'+label+'</h3><div class="grid">'+fig('game-'+place+'.jpg',label+' · installed and candidate')+'<article>')
    for side in ['before','candidate']:
        base=f'game/{side}/{place}/';html.append('<h3>'+('Installed' if side=='before' else 'Candidate')+'</h3><nav>'+link(base+'attack-60.mp4','Full chop')+link(base+'death-60.mp4','Fall')+link(base+'phases.json','Capture timing')+'</nav><p>'+' · '.join(link(base+x+'.png',x) for x in ['standing','walking','gather','windup','impact','hit','death','dead'])+'</p>')
    html.append('</article></div>')
html.append('<h2>Normal-speed gameplay</h2><p>Recorded at 30 fps. The trace beside each recording identifies the actual gait, travel speed, AI decisions and combat impacts. The arena holds the party invulnerable.</p>')
for key,label in [('wander','Standard wander'),('combat','Standard pursuit and full melee'),('maw','MAW pursuit')]:
    html.append('<h3>'+label+'</h3><div class="grid">')
    for s in ['before','candidate']:
        base=f'game/{s}/{key}/';html.append('<figure><video controls preload="metadata" playsinline src="'+base+'play.mp4"></video><figcaption>'+s+' · '+link(base+'ai_trace.log','AI and playback trace')+' · '+link(base+'play.mp4','Open MP4')+'</figcaption></figure>')
    html.append('</div>')
html.append('<h2>Distance and shadows</h2><p>Open each sheet at original size. Every row selects an actual colour or shadow mesh and the corresponding prop level. Each pair shows installed and fitted meshes at the same camera. The 450, 180 and 72 px labels use the projected reference height of 1.706 m.</p><div class="grid">')
for c in ['standing','attack']:
    for level in ['lod','shadow']:html.append(fig(f'{level}-{c}.jpg',c+' · '+('colour' if level=='lod' else 'shadow')))
html.append('</div><p>'+link('after/lod-images.json','Silhouette IoU and foreground SSIM for each range')+'</p><h3>Forced in-game levels</h3><div class="grid">')
for side in ('before','candidate'):
    base='game/'+side+'/lod/'
    html.append('<article>'+fig(base+'sheet.jpg',side+' · all three tiers')+'<p>'+' · '.join(link(base+f'p{px}-lod{level}.jpg',f'{px}px L{level}') for px in (450,180,72) for level in range(4))+'</p></article>')
html.append('</div><h2>Source and gates</h2>')
html.append('<p>'+ ' · '.join(link(u,t) for u,t in [('donor-actions.jpg','Native and archive motions'),('../work/preflight-bodies.jpg','Archived and MM7 bodies'),('chop.json','Boot, pelvis, chest and actual blade tracks'),('protection.json','Mesh, paint, gameplay and bindings'),('COORDINATOR-FIRST-GATE.md','Independent contact and blade timing'),('after/check-viewer.json','Viewer test'),('after/summon.log','Real melee and ranged on all tiers'),('after/mm7-validate.log','MM7 validation'),('after/every-binding.log','647 bindings')])+'</p><div class="grid">')
for side in ['before','after']:
    html.append('<article><h3>'+side+'</h3><ul>'+''.join('<li>'+link(side+'/'+u,t)+'</li>' for u,t in [('shared/gates.md','Anatomy, hands, fingers, all LODs'),('lod/scores.tsv','Culled three-view switch scores'),('lod/static.json','Static far maps, ramps and geometry'),('lod/shadow.json','Shadow distances at game scale 110'),('triangles.json','Dense triangle crossings'),('detail-contacts.json','Guard, closed blade, boots, hardware and panels'),('dense.json','Floor, contact phases, excursion, speed and jerk'),('weapon.json','Actual blade velocity and held sockets'),('mm7_m246.json','Regional motion and deformation'),('texture.json','UV atlas and fragments'),('floor.json','Shared floor'),('stride.json','Shared stride'),('gait-standard.json','Standard gait'),('gait-maw.json','MAW gait')])+'</ul></article>')
html.append('</div></html>');(p/'evidence.html').write_text('\n'.join(html))
