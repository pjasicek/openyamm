"""usage: python zoom.py <picture> <out.png>: eyes and fringe of the master, four times enlarged."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
sheet = Image.new('RGB', (1960, 1500))
sheet.paste(im.crop((106, 200, 596, 400)).resize((1960, 800), Image.BICUBIC), (0, 0))
sheet.paste(im.crop((106, 385, 596, 560)).resize((1960, 700), Image.BICUBIC), (0, 800))
sheet.save(sys.argv[2])
