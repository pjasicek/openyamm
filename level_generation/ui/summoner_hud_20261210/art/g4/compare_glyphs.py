"""The order pictures at their real size, side by side (CODEX_BRIEF_GLYPHS.md): each candidate in a dark well under the
normal rim, as the compass draws it, at 19.4 and 29 units on a 1080p screen (2.25 px per unit) and a 720p 4:3 screen
(1.5 px per unit), plus a 4x enlargement of the 720p 19.4-unit button. Writes glyph_compare.png."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RAW = HERE / 'raw'
SIZES = [(19.4, 2.25, '19.4 u 1080p'), (29, 2.25, '29 u 1080p'), (19.4, 1.5, '19.4 u 720p'), (29, 1.5, '29 u 720p')]
ROWS = [('attack', ['glyph_attack']),
        ('defend', ['glyph_defend', 'glyphs2/glyph2_defend_a', 'glyphs2/glyph2_defend_b']),
        ('stay', ['glyph_stay', 'glyphs2/glyph2_stay_a', 'glyphs2/glyph2_stay_b']),
        ('follow', ['glyph_follow', 'glyphs2/glyph2_follow_a', 'glyphs2/glyph2_follow_b']),
        ('recall', ['glyph_recall', 'glyphs2/glyph2_recall_a', 'glyphs2/glyph2_recall_b']),
        # Third round (CODEX_BRIEF_GLYPH_AGGRESSIVE.md): the installed Defend first, then the Aggressive candidates.
        ('aggressive', ['glyphs2/glyph2_defend_b', 'glyphs3/glyph3_aggressive_a', 'glyphs3/glyph3_aggressive_b',
                        'glyphs3/glyph3_aggressive_c'])]


def content(im):
    box = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop(box)
    side = max(im.size)
    sq = Image.new('RGBA', (side, side))
    sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    return sq


def button(glyph, px):
    """The button at `px` pixels across the well, drawn at 8x and scaled down once."""
    s = 8
    d = round(px * s)
    rim = Image.open(HERE / 'rim_normal.png').convert('RGBA')
    rs = round(d / 0.79)
    canvas = Image.new('RGBA', (rs, rs), (0, 0, 0, 0))
    well = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(well).ellipse((0, 0, d - 1, d - 1), fill=(10, 14, 12, 255))
    off = (rs - d) // 2
    canvas.alpha_composite(well, (off, off))
    g = glyph.resize((round(d * 0.74),) * 2, Image.LANCZOS)
    canvas.alpha_composite(g, ((rs - g.width) // 2, (rs - g.height) // 2))
    canvas.alpha_composite(rim.resize((rs, rs), Image.LANCZOS))
    out = round(rs / s)
    return canvas.resize((out, out), Image.LANCZOS)


def main():
    cols = 4
    cell_w, cell_h = 420, 130
    im = Image.new('RGBA', (140 + cols * cell_w, 40 + len(ROWS) * cell_h), (24, 30, 27, 255))
    dr = ImageDraw.Draw(im)
    for c, label in enumerate(['round 1 (aggressive: Defend)', 'candidate a', 'candidate b', 'candidate c']):
        dr.text((140 + c * cell_w + 10, 12), label, fill=(240, 220, 170, 255))
    for r, (order, files) in enumerate(ROWS):
        y = 40 + r * cell_h
        dr.text((10, y + 50), order, fill=(240, 220, 170, 255))
        for c, f in enumerate(files):
            path = RAW / f'{f}.png'
            if not path.exists():
                continue
            glyph = content(Image.open(path).convert('RGBA'))
            x = 140 + c * cell_w + 8
            for units, ppu, _ in SIZES:
                b = button(glyph, units * ppu)
                im.alpha_composite(b, (x, y + 10 + (66 - b.height) // 2))
                x += b.width + 6
            big = button(glyph, 19.4 * 1.5)
            big = big.resize((big.width * 3, big.height * 3), Image.NEAREST)
            im.alpha_composite(big, (x, y + 4))
    dr.text((10, im.height - 14), '  '.join(s[2] for s in SIZES) + ', then 720p 19.4 u at 3x', fill=(160, 150, 120, 255))
    im.save(HERE / 'glyph_compare.png')
    print(HERE / 'glyph_compare.png')


if __name__ == '__main__':
    main()
