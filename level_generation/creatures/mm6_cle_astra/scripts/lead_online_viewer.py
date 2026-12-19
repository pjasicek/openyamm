#!/usr/bin/env python3
"""Build review/viewer_online/ from review/viewer/: the three tiers at LOD 0 with every clip, self-contained, for publishing
as an artifact (no downloads, no hash links, own copy of three.js). Usage: lead_online_viewer.py ["colour note"]"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
SRC, OUT = P / 'review/viewer', P / 'review/viewer_online'
VENDOR = P.parent / 'mm6_goblin/review_20261006/vendor'
NOTE = sys.argv[1] if len(sys.argv) > 1 else ''


def swap(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    return text


OUT.mkdir(parents=True, exist_ok=True)
manifest = json.loads((SRC / 'manifest.json').read_text())
names = {'cle_a_lod0': 'A · Acolyte of Baa', 'cle_b_lod0': 'B · Cleric of Baa', 'cle_c_lod0': 'C · Priest of Baa'}
manifest['models'] = [m for m in manifest['models'] if m['id'] in names]
for model in manifest['models']:
    body, staff = model['url'].split('?')[0], (SRC / model['staff'].split('?')[0]).resolve()
    data = (SRC / body).read_bytes()
    assert hashlib.sha256(data).hexdigest() == model['sha256'], 'viewer is being rebuilt: ' + body
    (OUT / body).write_bytes(data)
    shutil.copyfile(staff, OUT / staff.name)
    model.update(url=body, staff=staff.name, label=names[model['id']])
for clip in manifest['clips'].values():
    for anchor in clip['anchors']:
        for k, image in enumerate(anchor['source_images']):
            for palette in ('674', '675', '676'):
                source = (SRC / image.replace('{palette}', palette)).resolve()
                shutil.copyfile(source, OUT / source.name)
            anchor['source_images'][k] = Path(image).name
for key in ('feedback', 'model', 'model_sha256'):
    manifest.pop(key, None)
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
# GLBs cannot be page files: they are uploaded as assets, and review/online_assets.json maps sha256 -> asset url.
links = json.loads((P / 'review/online_assets.json').read_text())
for model in manifest['models']:
    for key in ('url', 'staff'):
        digest = hashlib.sha256((OUT / model[key]).read_bytes()).hexdigest()
        if digest not in links:
            print('not uploaded yet:', model[key], digest)
        model[key] = links.get(digest, model[key])
(OUT / 'manifest.online.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
shutil.copytree(VENDOR, OUT / 'vendor', dirs_exist_ok=True)

page = (SRC / 'index.html').read_text()
page = swap(page, [
    ('<!doctype html>', '<!DOCTYPE html>'),
    ('<title>MM6 · Cleric of Baa · Astra</title>', '<title>Cleric of Baa viewer</title>\n<meta name="claude:search" content="'
     'Interactive 3D animation viewer for the Cleric of Baa with a staff, in three colour tiers. Pick a clip such as standing, '
     'walking, attack, cast or death, play it at any speed, step through frames and orbit the camera. Dark page with a large '
     '3D stage and a side panel; also a model viewer or turntable.">'),
    ('<p>Astra · MM6 · Stage 5 arm review · Compare tiers and LODs, or inspect a 30 fps clip at half frames. The staff follows the '
     'left fist.</p>', f'<p>MM6 · three tiers, nine clips. Pick a clip to play it, drag to orbit. {NOTE}</p>'),
    ('<p class="hint">Switching tiers preserves the animation time and camera. Shadow meshes are shown in grey.</p>',
     '<p class="hint">Switching tiers keeps the animation time and camera.</p>'),
    ('Tier and detail', 'Tier'), ('Mail hem', 'Skirt hem'),
    ('<details><summary>Reported problems</summary><ul id="issues"></ul></details>\n', ''),
    ('<button id="screenshot">Screenshot</button>', ''), ('<button id="download">Download notes</button>', ''),
    ('Save locally and copy or download to share.', 'Notes stay in this browser; copy them into the chat to share.'),
    ('../../../mm6_goblin/review_20261006/vendor/build/', './vendor/build/'),
    ('../../../mm6_goblin/review_20261006/vendor/addons/', './vendor/addons/'),
    ('"review.js"', '"./review.js"')])
(OUT / 'index.html').write_text(page)

code = (SRC / 'review.js').read_text()
a, b = code.index('function download(blob,name)'), code.index("$('copyAll').onclick")
code = code[:a] + code[b:]
a, b = code.index("$('screenshot').onclick"), code.index('function tick(now)')
code = code[:a] + code[b:]
a, b = code.index('  let initialPose;\n'), code.index('} catch(error) { $(\'error\').hidden=false; $(\'error\').textContent=\'Viewer')
code = code[:a] + """  await loadModel(manifest.default_model);
  showNotes();
  // A new version reloads the page: come back to the same tier, clip, frame, camera and unsent note.
  window.claude?.hot?.snapshot(() => ready ? state() : {});
  if (window.claude?.hot?.ready) window.claude.hot.ready(kept => kept?.clip ? restore(kept) : $('play').click());
  else $('play').click();
""" + code[b:]
code = swap(code, [
    ("const $ = id =>", "// Decode textures through <img>: fetching blob: URLs may be blocked where this page is hosted.\n"
     "globalThis.createImageBitmap = undefined;\nconst $ = id =>"),
    ("\\n${link(s)}`; }", "\\ncamera ${s.camera.map(n=>n.toFixed(3))} target ${s.target.map(n=>n.toFixed(3))}"
     "${s.highlights.length ? ' marks '+JSON.stringify(s.highlights) : ''}`; }"),
    ("function link(s = state()) { return location.href.split('#')[0] + '#' + encodeURIComponent(JSON.stringify(s)); }\n", ''),
    ("  selectClip($('clip').value);\n", "  selectClip($('clip').value); $('play').click();\n"),
    ('Download or copy notes', 'Copy the notes'),
    ('This link refers to a different model revision. Check the selected model before comparing.',
     'This note was made on an earlier version of the model.')])
(OUT / 'review.js').write_text(code)
files = sorted(p for p in OUT.rglob('*') if p.is_file())
print(len(files), 'files', round(sum(p.stat().st_size for p in files) / 2**20, 1), 'MiB')
