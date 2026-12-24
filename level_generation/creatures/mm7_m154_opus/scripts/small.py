"""small.py <in> <out> <width>: a picture scaled for looking at."""
import sys
from PIL import Image
i = Image.open(sys.argv[1]).convert('RGB'); w = int(sys.argv[3]); i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(sys.argv[2])
