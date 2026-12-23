"""The clay turnaround and head close-ups under the masters: review/stopA_turnaround.png, review/stopA_heads.png."""
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1] / 'review'
def stack(out, *names):
    ims = [Image.open(R / n).convert('RGB') for n in names]; w = max(i.width for i in ims); ims = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    s = Image.new('RGB', (w, sum(i.height for i in ims))); y = 0
    for i in ims: s.paste(i, (0, y)); y += i.height
    s.save(R / out); print(R / out, s.size)
stack('stopA_turnaround.png', 'inputs/masters.png', 'low.png'); stack('stopA_heads.png', 'inputs/heads.png', 'head_close.png')
