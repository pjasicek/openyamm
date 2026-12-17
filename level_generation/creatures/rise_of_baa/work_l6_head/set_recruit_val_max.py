"""One-off: recruit head_split.json: drop the pale_fill option, set skin_val_max for tier B."""
import json

p = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/scripts/head_split.json'
d = json.load(open(p))
d.pop('pale_fill', None)
d.pop('pale_fill_comment', None)
d['skin_val_max'] = {'b': 1.0}
d['skin_val_max_comment'] = ('tier B: the graded paint\'s brightest face skin (value over 0.95) joins the -25 L seam '
                             'shift; left out, it stayed pale in patches on the temples, cheeks and jaw')
open(p, 'w').write(json.dumps(d, indent=1) + '\n')
print(json.dumps(d, indent=1))
