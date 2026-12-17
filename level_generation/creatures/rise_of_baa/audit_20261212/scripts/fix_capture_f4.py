#!/usr/bin/env python3
"""Lane F4's before/after proof from a candidate body that is not in any viewer yet: an audit copy of the family's
review viewer in which the named tiers show the candidate (KHR variant skin selected, region ramps baked, LOD and
shadow nodes dropped, hidden-part materials kept hidden, the tier's held prop attached again), captured with the
audit's own plan (same cameras as the audit sheet), then one before/after sheet per topic.

    fix_capture_f4.py <family> <tier id>=<candidate glb>[@<skin>] [...] [--topics head,body,...]
        [--prop JOINT=GLB from the repo root] [--lane f4]
        -> audit_20261212/<family>/fix_<lane>/viewer/, <tier>/raw/*.jpg, <tier>_<topic>_before_after.jpg

The family's own viewer and the audit's raw shots are not touched. Captures run through capture.mjs on the review
server (port 8912). (fix_capture.py, another lane's, re-captures a viewer that already holds the fixed model.)
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(AUDIT.parent / 'scripts'))
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
from rob_review_viewer import attach_prop, bake_skin  # noqa: E402
sys.path.insert(0, str(HERE))
from sheets import fit, font  # noqa: E402


def finish(path):
    """Drop far LOD and shadow nodes."""
    doc, binary = read_glb(path)
    for node in doc['nodes']:
        if 'mesh' in node and any(k in doc['meshes'][node['mesh']].get('name', '') for k in ('LOD', 'Shadow')):
            node.pop('mesh')
    write_glb(path, doc, bytes(binary))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('family')
    ap.add_argument('tiers', nargs='+')
    ap.add_argument('--lane', default='f4')
    ap.add_argument('--topics', default='')
    ap.add_argument('--prop', action='append', default=[])
    a = ap.parse_args()
    fam = a.family
    plan = json.loads((AUDIT / fam / 'plan.json').read_text())
    out = AUDIT / fam / f'fix_{a.lane}'
    viewer = out / 'viewer'
    if viewer.exists():
        shutil.rmtree(viewer)
    shutil.copytree(REPO / plan['viewer'], viewer, ignore=shutil.ignore_patterns('*.glb'))
    html = (viewer / 'index.html').read_text()
    html = html.replace('"../../../mm6_goblin/', '"/level_generation/creatures/mm6_goblin/')
    (viewer / 'index.html').write_text(html)
    man = json.loads((viewer / 'manifest.json').read_text())
    if fam == 'executioner':
        # The installed viewer adds a suffix to the original audit ids.
        for item in man['models']:
            item['id'] = item['id'].removesuffix('_installed')
        assert [m['id'] for m in man['models']] == [t['id'] for t in plan['tiers']]
    wanted = {}
    for t in a.tiers:
        tid, rest = t.split('=', 1)
        glb, _, skin = rest.partition('@')
        wanted[tid] = (Path(glb) if Path(glb).is_absolute() else REPO / glb, skin)
    props = dict(p.split('=', 1) for p in a.prop)
    tiers = []
    for tier in plan['tiers']:
        if tier['id'] not in wanted:
            continue
        glb, skin = wanted[tier['id']]
        model = next(m for m in man['models'] if m['id'] == tier['id'])
        dst = viewer / model['url'].split('?')[0]
        doc, binary = read_glb(glb)
        bake_skin(doc, binary, skin or tier['skin'], dst)
        finish(dst)
        if fam == 'winged_priest' and 'Socket_Back' in props:
            # The proposed crescent is baked into the body here. The normal viewer
            # loads its installed version separately via an attachment URL.
            model.pop('attachments', None)
        for joint, pglb in props.items():
            attach_prop(dst, REPO / pglb, joint)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()
        model.update(url=f'{dst.name}?v={h[:12]}', sha256=h)
        model['label'] += f' · fix_{a.lane} candidate {glb.name}'
        tiers.append(tier)
        print('VIEWER', dst.relative_to(REPO), h[:12], 'skin', skin or tier['skin'])
    man['models'] = [m for m in man['models'] if m['id'] in wanted]
    man['default_model'] = man['models'][0]['id']
    man['model'] = man['models'][0]['url']
    man['model_sha256'] = man['models'][0]['sha256']
    (viewer / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
    topics = [t for t in a.topics.split(',') if t]
    fplan = dict(plan, viewer=str(viewer.relative_to(REPO)), tiers=[
        dict(t, shots=[s for s in t['shots'] if not topics or s['topic'] in topics]) for t in tiers])
    (out / 'plan.json').write_text(json.dumps(fplan, indent=1) + '\n')
    for t in tiers:
        raw = out / t['id'] / 'raw'
        if raw.exists():
            shutil.rmtree(raw)
    r = subprocess.run(['timeout', '--signal=TERM', '--kill-after=20', '3600', 'node', str(HERE / 'capture.mjs'),
                        str(out / 'plan.json'), str(out), '8912'], cwd=REPO)
    print('CAPTURE rc', r.returncode)
    size, lab = 600, 40
    for t in fplan['tiers']:
        by_topic = {}
        for s in t['shots']:
            by_topic.setdefault(s['topic'], []).append(s)
        for topic, shots in by_topic.items():
            cols = min(len(shots), 4)
            nrow = (len(shots) + cols - 1) // cols
            sheet = Image.new('RGB', (cols * size, 34 + 2 * nrow * (size + lab)), (24, 26, 30))
            d = ImageDraw.Draw(sheet)
            d.text((8, 6), f'{fam} · {t["id"]} · {topic} · audit (before) above fix_{a.lane} (after)',
                   fill=(255, 220, 120), font=font(20))
            for k, s in enumerate(shots):
                rr, c = divmod(k, cols)
                for j, base in enumerate((AUDIT / fam / t['id'] / 'raw', out / t['id'] / 'raw')):
                    x, y = c * size, 34 + (2 * rr + j) * (size + lab)
                    text = f'{"before" if j == 0 else "after"} · {s["label"]}'
                    d.text((x + 6, y + 10), text, fill=(230, 230, 230), font=fit(d, text, size - 12))
                    p = base / f'{s["name"]}.jpg'
                    if p.exists():
                        sheet.paste(Image.open(p).convert('RGB').resize((size, size)), (x, y + lab))
            dst = out / f'{t["id"]}_{topic}_before_after.jpg'
            sheet.save(dst, quality=88)
            print('SHEET', dst.relative_to(REPO))
    return r.returncode


if __name__ == '__main__':
    raise SystemExit(main())
