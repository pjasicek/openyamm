"""Step F1: the head master (four heads on one sheet) resampled into the frame shared by all face work: x' = 640 on the middle line, nose tip at y' = 556, one pixel = K metres in the rest pose -> references_head/{front,left}.png."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; SRC = P.parent / 'mm6_natf_codex/references_hd/head_design.png'; F = 1.963; FRONT = (271.5, 384.); LEFT = (1013., 389.); H = P / 'references_head'
def frame(im, cx, cy, tx, ty, size=(1280, 1254)): return im.transform(size, Image.AFFINE, (1 / F, 0, cx - tx / F, 0, 1 / F, cy - ty / F), Image.BICUBIC, fillcolor=(240, 240, 240))
if __name__ == '__main__':
    im = Image.open(SRC).convert('RGB'); frame(im, *FRONT, 640, 556).save(H / 'front.png'); frame(im, *LEFT, 300, 556).save(H / 'left.png')
