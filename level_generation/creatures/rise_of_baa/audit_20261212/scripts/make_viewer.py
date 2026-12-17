#!/usr/bin/env python3
"""An audit copy of a family's review viewer with every bound attachment shown: where bindings_draft.yml attaches a
prop on a node that has no rigid primitive in the review viewer GLB (the review viewer was built without it), the
prop is added with rob_review_viewer.attach_prop (rigid on that node, as the engine binds it). The family's own
viewer is not touched; the copy lives in audit_20261212/<family>/viewer/.

    make_viewer.py <family>     (after attachments.py; then rerun inventory.py so the audit uses the copy)
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
ROB = AUDIT.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(ROB / 'scripts'))
from rob_review_viewer import attach_prop  # noqa: E402


def main():
    fam = sys.argv[1]
    rows = json.loads((ROB / 'viewer/families.json').read_text())['families']
    row = next(r for r in rows if r['id'] == fam)
    src = REPO / 'level_generation/creatures' / row['dir'] / 'review/viewer'
    att = json.loads((AUDIT / 'attachments.json').read_text())[fam]
    dst = AUDIT / fam / 'viewer'
    tmp = AUDIT / fam / '.viewer_tmp'
    if tmp.exists():
        shutil.rmtree(tmp)
    shutil.copytree(src, tmp)
    html = (tmp / 'index.html').read_text()
    html = html.replace('"../../../mm6_goblin/', '"/level_generation/creatures/mm6_goblin/')
    (tmp / 'index.html').write_text(html)
    man = json.loads((tmp / 'manifest.json').read_text())
    added = {}
    for mod in man['models']:
        glb = tmp / mod['url'].split('?')[0]
        for model, node, shown in att.get(mod['id'], []):
            if shown:
                continue
            attach_prop(glb, REPO / 'assets_source' / model, node)
            added.setdefault(mod['id'], []).append([model, node])
            mod['label'] += f' · audit: + {Path(model).stem} on {node}'
    (tmp / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
    (tmp / 'AUDIT_COPY.json').write_text(json.dumps({'source': str(src.relative_to(REPO)), 'added': added},
                                                    indent=1) + '\n')
    if dst.exists():
        shutil.rmtree(dst)
    tmp.rename(dst)
    print('VIEWER', fam, dst, added)


if __name__ == '__main__':
    main()
