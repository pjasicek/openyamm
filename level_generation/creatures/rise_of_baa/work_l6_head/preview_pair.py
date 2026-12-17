"""Probe: textures/review_head_<t>_raw_graded.png beside its region-ramp preview, 768 px each.
Usage: preview_pair.py <family> <tier>"""
import sys

from PIL import Image

f, t = sys.argv[1:3]
C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
a = Image.open(f'{C}/rob_{f}_claude/textures/review_head_{t}_raw_graded.png').convert('RGB').resize((768, 768))
b = Image.open(f'{C}/rob_{f}_claude/textures/review_head_{t}_preview.png').convert('RGB').resize((768, 768))
s = Image.new('RGB', (1536, 768))
s.paste(a, (0, 0))
s.paste(b, (768, 0))
s.save(f'{C}/rise_of_baa/work_l6_head/{f}_{t}_preview_check.png')
