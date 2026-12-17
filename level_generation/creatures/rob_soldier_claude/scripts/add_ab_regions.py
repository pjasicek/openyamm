"""Add tiers A and B to tier_regions.json (boots, red sash, blue cloth; A also the grey quilting), like C's rows.
The sash takes saturation >= 0.65 only: the hands (skin, about 0.45-0.6) lie in its height band in the bind pose.
Master rows from the passed A/B masters (boot tops: A 1128, B 1166 of 1536; sash ~0.37-0.41; sleeves and trousers).
Usage: add_ab_regions.py <tier_regions.json>"""
import json
import sys

p = sys.argv[1]
d = json.load(open(p))
red = [[0, 15], [340, 360]]


def boots(rows):
    return dict(name='boots', y=[0.0, 0.3], hue=[[16, 335]], target='masters', master_rows=rows,
                master_hue=[[12, 45]], master_sat=[0.2, 0.75], val=[0.0, 0.6])


sash = dict(name='red sash', y=[0.85, 1.25], hue=red, sat=[0.65, 1.0], target='masters', master_rows=[0.34, 0.45],
            master_hue=red, master_sat=[0.45, 1.0])
blue = dict(name='blue cloth', hue=[[200, 265]], sat=[0.35, 1.0], target='masters', master_rows=[0.15, 0.75],
            master_hue=[[200, 265]], master_sat=[0.45, 1.0])
quilt = dict(name='grey quilting', y=[0.85, 1.5], sat=[0.0, 0.2], val=[0.35, 1.0], target='masters',
             master_rows=[0.17, 0.5], master_hue=[[0, 360]], master_sat=[0.0, 0.15])
d['a'] = [boots([0.75, 0.97]), sash, blue, quilt]
d['b'] = [boots([0.78, 0.97]), sash, blue]
json.dump(d, open(p, 'w'), indent=1)
print(list(d))
