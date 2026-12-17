#!/usr/bin/env python3
"""One-off edit (lane L8, 2026-12-10, coordinator: viewers must be rebuilt atomically): make rob_review_viewer.py
write every file through a temp file + os.replace, GLBs first, the manifest last, stale GLBs removed only after the
new manifest is in place; and mark_installed.py write families.json the same way."""
from pathlib import Path

S = Path(__file__).resolve().parent
p = S / 'rob_review_viewer.py'
t = p.read_text()
helper = '''

def atomic_write(path, data):
    """Write bytes or text so a reader (the review page) never sees a half-written file: temp file beside it, then
    os.replace. The manifest is written last, so it only names complete GLBs."""
    path = Path(path)
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    if isinstance(data, str):
        tmp.write_text(data)
    else:
        tmp.write_bytes(data)
    os.replace(tmp, path)

'''
assert 'def atomic_write' not in t
t = t.replace('\n\ndef lin(c):', helper + '\ndef lin(c):', 1)
if '\nimport os\n' not in t:
    t = t.replace('import copy\n', 'import copy\nimport os\n', 1)
t = t.replace("    write_glb(out_path, doc, bytes(binary))",
              "    tmp = Path(out_path).with_name(f'.{Path(out_path).name}.tmp{os.getpid()}')\n"
              "    write_glb(tmp, doc, bytes(binary))\n    os.replace(tmp, out_path)", 1)
t = t.replace("(viewer / 'index.html').write_text(html)", "atomic_write(viewer / 'index.html', html)", 1)
t = t.replace("(viewer / 'review.js').write_text(js)", "atomic_write(viewer / 'review.js', js)", 1)
t = t.replace("    for old in viewer.glob('*.glb'):\n        old.unlink()\n", "    stale = set(viewer.glob('*.glb'))\n", 1)
t = t.replace("    (viewer / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\\n')\n",
              "    atomic_write(viewer / 'manifest.json', json.dumps(manifest, indent=1) + '\\n')\n"
              "    for old in stale - {viewer / m['url'].split('?')[0] for m in models}:\n        old.unlink()\n", 1)
assert t.count('atomic_write(') == 4 and 'stale = set' in t and 'os.replace(tmp, out_path)' in t, 'patch incomplete'
p.write_text(t)

m = S / 'mark_installed.py'
u = m.read_text()
u = u.replace("PATH.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\\n')",
              "tmp = PATH.with_name('.families.json.tmp')\ntmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "
              "'\\n')\nos.replace(tmp, PATH)  # atomic: the composite page may be reading it", 1)
u = u.replace('import json\n', 'import json\nimport os\n', 1)
assert 'os.replace(tmp, PATH)' in u
m.write_text(u)
print('patched')
