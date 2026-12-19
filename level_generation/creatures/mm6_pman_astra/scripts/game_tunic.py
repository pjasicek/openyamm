"""Measure the lead's New Sorpigal tour without resampling or removing dark texels."""
from pathlib import Path
import json
import numpy as np
from PIL import Image

out = Path(__file__).resolve().parents[1] / 'review/ingame'
# Same height and width on bare cloth below the V, excluding the belt and sleeves.
boxes = dict(A=(1244,529,1284,581), B=(780,529,820,581), C=(320,515,360,567))

def measure(run):
    frame = Image.open(out/run/'01-close.png').convert('RGB')
    assert frame.size == (1600,900)
    row = {}
    for tier, box in boxes.items():
        rgb = np.asarray(frame.crop(box)).reshape(-1,3)
        y = rgb @ [.2126,.7152,.0722]
        row[tier] = dict(rgb=rgb.mean(0).round(2).tolist(), mean=y.mean().round(3),
                         p10=np.percentile(y,10).round(3), sd=y.std().round(3))
    print(run,row)
    return row

if __name__ == '__main__':
    data = dict(boxes=boxes, before=measure('before'))
    (out.parent/'s3/tunic.json').write_text(json.dumps(data,indent=2)+'\n')
