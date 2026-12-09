"""Builds the clean backdrops for proposal B (the hero and skull panels removed from the top left, since B moves
them into the party frame).
- art/backdrop_5m_2560.png: the 2560x1440 no-buff shot; the panels' sky is filled with the sky right of them.
- art/backdrop_1m_1600.png: the 1600x900 one-member shot; its panels are covered with the clean 2560 sky scaled 1/1.6
  (the same camera)."""
from PIL import Image
root = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/'


def feathered_mask(size, feather, edges):
    mask = Image.new('L', size, 255)
    px = mask.load()
    w, h = size
    for y in range(h):
        for x in range(w):
            d = feather
            if 'l' in edges:
                d = min(d, x)
            if 'r' in edges:
                d = min(d, w - 1 - x)
            if 't' in edges:
                d = min(d, y)
            if 'b' in edges:
                d = min(d, h - 1 - y)
            if d < feather:
                px[x, y] = int(255 * d / feather)
    return mask


big = Image.open(root + 'refs/current_5members_nobuffs_2560x1440.png').convert('RGBA')
# panels: x 9..346, y 96..256 (top bar ends at y 78)
# Mirror the sky right of the panels about x = 352, so the clouds run on across the seam.
x0, y0, x1, y1 = 0, 80, 352, 268
src = big.crop((352, y0, 704, y1)).transpose(Image.FLIP_LEFT_RIGHT)
big.paste(src, (x0, y0), feathered_mask(src.size, 10, 'b'))
big.save(root + 'proposal_b/art/backdrop_5m_2560.png')
big.crop((0, 0, 900, 320)).save('/tmp/claude-1000/s/220669977138/scratchpad/propb_clean2560.png')

small = Image.open(root + 'refs/current_1member_1600x900.png').convert('RGBA')
scaled = big.resize((1600, 900), Image.LANCZOS)
x0, y0, x1, y1 = 0, 50, 236, 172
patch = scaled.crop((x0, y0, x1, y1))
small.paste(patch, (x0, y0), feathered_mask(patch.size, 12, 'rb'))
small.save(root + 'proposal_b/art/backdrop_1m_1600.png')
small.crop((0, 0, 500, 260)).save('/tmp/claude-1000/s/220669977138/scratchpad/propb_clean1600.png')
