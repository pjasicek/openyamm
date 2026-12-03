"""Configure the established compare viewer for the two project exports; capture its visible stage."""
from pathlib import Path
import json
import os
import struct
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import sys
import yaml
from PIL import Image, ImageOps, ImageDraw, ImageFont

P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
D = P/'review/viewer'
D.mkdir(exist_ok=True)
original = C/'audit_mm678_20261111/compare_viewer'
native_scales = json.loads((C/'mm7_m398/manifest.json').read_text())['native_frame_scales']
tiers = []
for i,(before,after) in enumerate(zip(*[yaml.safe_load(f.read_text()) for f in
        [P/'work/before_rework/actors_entries.yml',P/'actors_entries.yml']])):
    row = {'descriptor':before['descriptor']}
    for side,b in [('before',before),('after',after)]:
        row[side] = dict(skin=b['skin'],scale=b['scale']*(native_scales[i]/native_scales[0] if b.get('scale_reference') else 1.),yaw=b['yaw_offset'],
                         attachments=[{'url':os.path.relpath((P/'export'/Path(a['model']).name) if side=='after' else REPO/'assets_source'/a['model'],D),'node':a['node']}
                                      for a in b['attachments']],
                         clips={**b['clips'],**{k:b['animation'][k] for k in ('cast','run','sprint')}})
    tiers.append(row)
tiers_manifest = {'models':[dict(stem='mm7_m398',worlds=['mm7'],name='Skeleton Warrior',streams=['rebuild'],
                          tiers=tiers,notes=[],before='../../work/before_rework/mm7_m398.glb',
                          after='../../export/mm7_m398.glb')]}
(D/'manifest.json').write_text(json.dumps(tiers_manifest,indent=2))
s = (original/'index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
s = s.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Left shows the MM7 source backup. Right shows the MM9 donor candidate.')
s = s.replace('After (installed)','Candidate').replace('scale / (t.before.scale || 1)','scale / 119.5')
s = s.replace('const size = box.getSize', 'box.min.set(-0.65, 0, -0.5); box.max.set(0.65, 2.08, 0.5);\n  const size = box.getSize')
s = s.replace('dist = h * 2.2','dist = h * 2.45')
s = s.replace('side.root = null; side.gltf', 'side.attach = []; side.root = null; side.gltf')
# The runtime inherits a carrier's variant on both props.
s = s.replace('await applyVariant(s, b.skin);', '''await applyVariant(s, b.skin);
    for (const gltf of s.attach) await applyVariant({gltf}, b.skin);''')
(D/'index.html').write_text(s)
if '--capture' not in sys.argv:
    sys.exit(0)

s = (C/'claude_shared/check_viewer.mjs').read_text()
s = s.replace("import { spawn }", "import { spawn, execFileSync }")
s = s.replace("chrome.kill('SIGKILL');", """const checked = execFileSync('ps',['-o','pid,ppid,cmd','-p',String(chrome.pid)],{encoding:'utf8'});
  if (checked.includes(profile) && Number(checked.trim().split('\\n').pop().trim().split(/\\s+/)[1]) === process.pid) chrome.kill('SIGTERM');""")
s = s.replace("await send('Page.navigate'", """await send('Emulation.setDeviceMetricsOverride', { width:1660,height:840,deviceScaleFactor:1,mobile:false });
await send('Page.navigate'""",1)
s = s.replace("switches.push({ model, clip, ok:", """const fraction = {Standing:0,Walking:.24,Attack:.572,Hit:.42}[clip];
      if (fraction !== undefined && s.ready === 'true') {
        await send('Runtime.evaluate', {expression:
          `(() => {const e=document.getElementById('scrub');e.value=${fraction};e.dispatchEvent(new Event('input'))})()`});
        await sleep(350);
        const box = (await send('Runtime.evaluate',{expression:"JSON.stringify(document.querySelector('#stage').getBoundingClientRect())",returnByValue:true})).result;
        const {x,y,width,height} = JSON.parse(box.value);
        const shot = await send('Page.captureScreenshot',{format:'png',clip:{x,y,width,height,scale:1}});
        const fs = await import('node:fs'); const output = process.env.REVIEW_DIR;
        fs.writeFileSync(join(output,'captures',model+'-'+clip+'.png'),Buffer.from(shot.data,'base64'));
        if (clip === 'Standing') {
          const mat = await send('Runtime.evaluate',{expression:'JSON.stringify(window.debugMaterials())',returnByValue:true});
          fs.writeFileSync(join(output,'metrics','material-'+model+'.json'),mat.result.value);
        }
      }
      switches.push({ model, clip, ok:""")
s = s.replace("{ stdio: 'ignore' }","{ stdio: ['ignore','ignore','inherit'] }").replace("const checked = execFileSync","if (chrome.exitCode !== null) process.exit(code); const checked = execFileSync")
checker = P/'work/check_viewer.mjs'
checker.write_text(s)
(P/'review/captures').mkdir(exist_ok=True)
# A private loopback server also works when the coordinator's review server is offline.
class CaptureHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1',0),partial(CaptureHandler,directory=str(REPO))) as server:
    server.daemon_threads = True
    thread = Thread(target=server.serve_forever,daemon=True)
    thread.start()
    url = f'http://127.0.0.1:{server.server_port}/'+D.relative_to(REPO).as_posix()+'/?view=three-quarter&t=0#mm7_m398'
    try:
        with (P/'review/metrics/viewer-check.json').open('w') as stream:
            subprocess.run(['node',str(checker),url],stdout=stream,check=True,env={**os.environ,'REVIEW_DIR':str(P/'review')})
    finally:
        server.shutdown()
        thread.join()
# Resolve LOD0 through the same variant indices the actor binding selects in the engine.
material_paths = {}
for i,tier in enumerate(tiers):
    side = tier['after']
    sources = [('Skeleton',P/'export/mm7_m398.glb')]+[(a['node'],(D/a['url']).resolve()) for a in side['attachments']]
    surfaces = {}
    for node,path in sources:
        with path.open('rb') as f:
            f.seek(12)
            length,kind = struct.unpack('<I4s',f.read(8))
            assert kind==b'JSON'
            doc = json.loads(f.read(length))
        mesh = next(m for m in doc['meshes'] if m.get('name')==node)
        prim = mesh['primitives'][0]
        names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
        vi = names.index(side['skin'])
        mi = next(b['material'] for b in prim['extensions']['KHR_materials_variants']['mappings'] if vi in b['variants'])
        mat = doc['materials'][mi]
        def texture(info):
            index = doc['textures'][info['index']]['source']
            image = doc['images'][index]
            return dict(image=index,name=image.get('name'),mime=image['mimeType'])
        pbr = mat['pbrMetallicRoughness']
        surfaces[node] = dict(file=os.path.relpath(path,P),variant=vi,material_index=mi,material=mat['name'],
                              base_color=texture(pbr['baseColorTexture']),normal=texture(mat['normalTexture']),
                              metallic_roughness=texture(pbr['metallicRoughnessTexture']))
    material_paths[side['skin']] = surfaces
    active = dict(json.loads((P/f'review/metrics/material-{i}.json').read_text()))['after']
    assert {row[1] for row in active}==set(surfaces)
    assert all(row[2].split('.')[0]==surfaces[row[1]]['material'] and row[3] for row in active)
(P/'review/metrics/material-paths.json').write_text(json.dumps(material_paths,indent=2)+'\n')
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for i,tier in enumerate('ABC'):
    with Image.open(P/f'review/captures/{i}-Standing.png') as reference:
        row_height = 44+round(700*reference.height/reference.width)
    sheet = Image.new('RGB',(1400,2*row_height),'#15161b')
    for j,clip in enumerate(['Standing','Walking','Attack','Hit']):
        im = Image.open(P/f'review/captures/{i}-{clip}.png')
        pic = ImageOps.contain(im,(700,480))
        x,y = (j%2)*700,(j//2)*row_height
        sheet.paste(pic,(x+(700-pic.width)//2,y+36))
        ImageDraw.Draw(sheet).text((x+12,y+6),f'Skeleton Warrior {tier}   /   {clip}',fill='white',font=font)
    sheet.save(P/f'review/tier-{tier}.png')
