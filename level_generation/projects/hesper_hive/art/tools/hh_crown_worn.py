"""Fit the transparent Pyre Crown master to the native helmet's four paper-doll placements."""
from pathlib import Path
from PIL import Image

art = Path(__file__).resolve().parents[1]
repo = art.parents[3]
master = Image.open(art / 'ui/finished/hh_crown_master.png').convert('RGBA')
master = master.crop(master.getchannel('A').getbbox())
for view in (1, 2, 4, 5):
    with Image.open(repo / f'assets_dev/engine/icons_x2/item258v{view}.png') as native:
        width, height = native.size
        left, _, right, bottom = native.convert('RGBA').getchannel('A').getbbox()
    # The game positions the top-left corner of each native canvas on the doll.
    # The crown band sits on the native brow; its shorter horns leave transparency above it.
    painted = master.resize((right - left, round(master.height * (right - left) / master.width)),
                            Image.Resampling.LANCZOS)
    worn = Image.new('RGBA', (width, height))
    worn.alpha_composite(painted, (left, bottom - painted.height))
    worn.save(art / f'ui/install/icons_x2/hh_crownv{view}.png')
