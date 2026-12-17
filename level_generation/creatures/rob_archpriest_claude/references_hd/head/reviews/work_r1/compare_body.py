from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
body = Image.open(HEAD / "raw" / "input_front_head.png").convert("RGBA")
head = Image.open(HEAD / "01_front.png").convert("RGBA")
print("input_front_head size", body.size)


def stats(im, box, label):
    a = np.array(im.crop(box)).astype(float)
    m = a[:, :, 3] > 200
    rgb = a[:, :, :3][m]
    print(label, box, "mean rgb", rgb.mean(axis=0).round(1), "n", int(m.sum()))


# scale body crop so eye distance roughly matches; just save side by side at 600 px height
h = 900
b2 = body.resize((int(body.width * h / body.height), h))
h2 = head.resize((h, h))
sheet = Image.new("RGB", (b2.width + h2.width, h), (128, 128, 128))
sheet.paste(b2, (0, 0), b2)
sheet.paste(h2, (b2.width, 0), h2)
sheet.save(WORK / "body_vs_head_front.png")
# skin samples: forehead centre and cheek of head master
stats(head, (590, 330, 670, 380), "head forehead")
stats(head, (480, 500, 540, 560), "head cheek R")
stats(head, (590, 780, 670, 860), "head neck")
stats(head, (591, 50, 661, 120), "head hair top")
stats(head, (150, 700, 250, 800), "head hair side")
