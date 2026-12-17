"""Write scripts/rob_review_viewer_roc.py: a project copy of rise_of_baa/scripts/rob_review_viewer.py whose head focus
falls back to the front quarter of the body when the upright rule finds no vertices (the roc: wings raised high, head
low and forward, so the shared rule's 'upper body, centre column, in front' set is empty and np.percentile fails).
It also lifts that head by the Fly clip's root offset (the roc hovers above its bind pose). Everything else is the
shared script unchanged."""
from pathlib import Path

here = Path(__file__).resolve().parent
src = here.parents[1] / 'rise_of_baa/scripts/rob_review_viewer.py'
s = src.read_text()
# the copy sits at the same depth (rob_roc_claude/scripts), so REPO = parents[4] holds
old = """        col = pts[(np.abs(pts[:, 0] - c[0]) < 0.08 * size) & (pts[:, 2] > c[2]) & (pts[:, 1] > lo[1] + 0.6 * h)]
        head = col[col[:, 1] > np.percentile(col[:, 1], 60)].mean(0)
        head_distance = size * 0.8"""
new = """        col = pts[(np.abs(pts[:, 0] - c[0]) < 0.08 * size) & (pts[:, 2] > c[2]) & (pts[:, 1] > lo[1] + 0.6 * h)]
        if len(col):
            head = col[col[:, 1] > np.percentile(col[:, 1], 60)].mean(0)
            head_distance = size * 0.8
        else:
            # the head: the body's front quarter (|x| small, the wings out), lifted by the Fly clip's root offset at
            # its first key (the roc hovers 0.26 above its bind pose; the shots are taken in Fly)
            front = pts[(pts[:, 2] > hi[2] - 0.25 * (hi[2] - lo[2])) & (np.abs(pts[:, 0] - c[0]) < 0.08 * size)]
            head = front.mean(0)
            fly = next((a for a in doc.get('animations', []) if a.get('name') == 'Fly'), None)
            for ch in (fly or {}).get('channels', []):
                node = doc['nodes'][ch['target']['node']]
                if ch['target']['path'] == 'translation' and node.get('name') == 'Root':
                    key0 = accessor(doc, binary, fly['samplers'][ch['sampler']]['output'])[0]
                    head = head + (np.asarray(key0) - np.asarray(node.get('translation', [0, 0, 0])))
            head_distance = size * 0.45"""
assert old in s
s = s.replace(old, new, 1)
(here / 'rob_review_viewer_roc.py').write_text(s)
print('WROTE', here / 'rob_review_viewer_roc.py')
