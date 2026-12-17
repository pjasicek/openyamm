"""One-off edit of scripts/compose_tier.py (lane L9 copies): rob.json "value_gain": {"<tier>": k} scales the graded
colour (sRGB) by k after the grade and the dark floor, so the torso and legs match Maestro's value
(value_vs_maestro.py, ratio 0.9-1.1; orchestrator 2026-12-11, L7's lesson: Meshy paints come out too light).
Usage: patch_value_gain.py <compose_tier.py>"""
import sys
p = sys.argv[1]
s = open(p).read()
if 'value_gain' in s:
    print('already', p)
    sys.exit()
block = """
gain = float(CFG.get('value_gain', {}).get(tier, 1.0))
if gain != 1.0:
    # torso and legs to Maestro's value (value_vs_maestro.py ratio 0.9-1.1): the graded sRGB colour scaled by gain
    gp = T / f'rob_{tier}_raw_graded.png'
    g = np.asarray(Image.open(gp).convert('RGB'), np.float32) * gain
    Image.fromarray(np.clip(g, 0, 255).round().astype(np.uint8)).save(gp)
    report['value_gain'] = gain
"""
anchor = "    Image.fromarray(lifted.round().astype(np.uint8)).save(gp)\n"
if anchor in s:
    s = s.replace(anchor, anchor + block, 1)
else:
    anchor = "report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'\n"
    assert anchor in s
    s = s.replace(anchor, anchor + block, 1)
open(p, 'w').write(s)
print('patched', p)
