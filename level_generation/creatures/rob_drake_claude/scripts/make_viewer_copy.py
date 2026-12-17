"""Write scripts/rob_review_viewer_drake.py: a project copy of rise_of_baa/scripts/rob_review_viewer.py whose head
focus is lifted by the Fly clip's root offset at its first key. The MM8 wyvern hovers 0.32 above its bind pose in Fly
(the node "Scene Root"), and every shot is taken in Fly (it has no standing clip), so the shared bind-pose head focus
framed the legs. Everything else is the shared script unchanged (the copy sits at the same depth, so REPO holds)."""
from pathlib import Path

here = Path(__file__).resolve().parent
src = here.parents[1] / 'rise_of_baa/scripts/rob_review_viewer.py'
s = src.read_text()
old = "    r = lambda v: [round(float(x), 4) for x in v]  # noqa: E731\n"
new = """    fly = next((a for a in doc.get('animations', []) if a.get('name') == 'Fly'), None)
    for ch in (fly or {}).get('channels', []):
        node = doc['nodes'][ch['target']['node']]
        if ch['target']['path'] == 'translation' and node.get('name') == 'Scene Root':
            key0 = accessor(doc, binary, fly['samplers'][ch['sampler']]['output'])[0]
            head = head + (np.asarray(key0) - np.asarray(node.get('translation', [0, 0, 0])))
""" + old
assert s.count(old) == 1
s = s.replace(old, new, 1)
(here / 'rob_review_viewer_drake.py').write_text(s)
print('WROTE', here / 'rob_review_viewer_drake.py')
