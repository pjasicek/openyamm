"""Print the bounding boxes of the connected pieces of a mask image.

Usage: l1_mask_bbox.py mask.png...
A pixel counts when any channel (alpha included) is over 0 after greyscale
conversion of RGB, or its alpha is over 0 for RGBA masks.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def main():
    for path in sys.argv[1:]:
        im = Image.open(path)
        arr = np.asarray(im)
        if arr.ndim == 3:
            mask = arr[..., :3].max(axis=2) > 0
            if arr.shape[2] == 4:
                mask &= arr[..., 3] > 0
        else:
            mask = arr > 0
        labels, count = ndimage.label(mask)
        print(f"{path}: {int(mask.sum())} px in {count} pieces")
        for index, box in enumerate(ndimage.find_objects(labels), start=1):
            size = int((labels[box] == index).sum())
            print(f"  {size} px x {box[1].start}-{box[1].stop - 1} y {box[0].start}-{box[0].stop - 1}")


if __name__ == "__main__":
    main()
