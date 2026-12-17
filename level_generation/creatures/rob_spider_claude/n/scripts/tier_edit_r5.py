"""r5: tier_finish.py handles either model (rob_spider has Spider_A only, rob_spider_widow Spider_B and Spider_C);
export_spider.py applies the big-abdomen variant (ABD env, abd_variant.py) to the textured mesh."""
from pathlib import Path

D = Path(__file__).resolve().parent
t = D / 'tier_finish.py'
s = t.read_text()
rep = [("a = doc['materials'][mats['Spider_A']]\nfor k in ('openyamm_region_mask', 'openyamm_region_ramps'):\n"
        "    a.get('extras', {}).pop(k, None)\n",
        "if 'Spider_A' in mats:\n    a = doc['materials'][mats['Spider_A']]\n"
        "    for k in ('openyamm_region_mask', 'openyamm_region_ramps'):\n        a.get('extras', {}).pop(k, None)\n"
        "if 'Spider_C' not in mats:\n    RV.write_glb(dst, doc, bytes(binary))\n"
        "    print('TIERS A plain base;', mats)\n    sys.exit()\n"),
       ("Usage: tier_finish.py in.glb out.glb <c basecolor png>",
        "Either material may be absent (rob_spider: A only; rob_spider_widow: B and C).\n"
        "Usage: tier_finish.py in.glb out.glb <c basecolor png>")]
for old, new in rep:
    assert s.count(old) == 1, old[:50]
    s = s.replace(old, new)
t.write_text(s)
e = D / 'export_spider.py'
s = e.read_text()
old = "mesh = bpy.data.objects['Spider']; rig = bpy.data.objects['Spider_Rig']; me = mesh.data\n"
assert s.count(old) == 1
s = s.replace(old, old + "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nimport abd_variant\n"
              "abd_variant.apply(mesh, rig, os.environ.get('ABD', ''))   # big-abdomen variant (rob_spider_widow)\n")
e.write_text(s)
print('EDITED tier_finish, export_spider')
