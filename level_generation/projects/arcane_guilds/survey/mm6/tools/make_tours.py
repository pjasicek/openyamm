"""Write the screenshot tours (party-foot positions on the terrain, yaw in radians, 0 = +X, pi/2 = +Y).

    python3 -I tools/make_tours.py   -> captures/tour_<stem>.yml
"""

import math
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData  # noqa: E402

HERE = Path(__file__).resolve().parents[1]

# name, camera x, y, look-at x, y, pitch, height above ground
SHOTS = {
    'oute3': [
        ('guild_elements_ns', -5384, -2700, -5384, -1000, 0.10, 0),
        ('guild_self_ns', -13952, -2900, -13952, -700, 0.12, 0),
        ('site_ns_a_street', -6300, -2950, -6516, -4588, -0.12, 0),
        ('site_ns_a_above', -6516, -2600, -6516, -4588, -0.55, 1400),
        ('site_ns_b_street', -12300, -2950, -12532, -4588, -0.12, 0),
        ('site_ns_b_above', -12532, -2600, -12532, -4588, -0.55, 1400),
        ('site_ns_c_street', -6200, -8900, -4724, -8556, -0.02, 0),
    ],
    'outc2': [
        ('guild_fire_fh', -900, 4300, 984, 4592, 0.08, 0),
        ('guild_body_fh', 2872, 7380, 2872, 6000, 0.12, 0),
        ('guild_quarter_fh_above', 5600, 4600, 1500, 6800, -0.35, 1300),
        ('house_magic_richw_fh', -350, 3700, 544, 3520, 0.05, 0),
        ('house_mid3_housen2_fh', 6408, 9800, 6408, 8900, 0.08, 0),
        ('guild_spirit_fh', -1300, 13000, -1784, 11200, 0.0, 0),
        ('site_fh_a_street', -500, 13050, -256, 11616, -0.08, 0),
        ('site_fh_a_above', -256, 13400, -256, 11616, -0.5, 1400),
        ('site_fh_b_street', 9000, 6800, 7232, 7232, -0.04, 0),
        ('site_fh_b_above', 9200, 7232, 7232, 7232, -0.5, 1400),
        ('site_fh_c_street', 8940, 6400, 8940, 5028, -0.06, 0),
    ],
}


def main():
    out_dir = HERE / 'captures'
    out_dir.mkdir(exist_ok=True)
    for stem, shots in SHOTS.items():
        data = MapData(stem)
        tour = {'output_dir': str(HERE / 'pictures' / 'raw' / stem), 'exit': True, 'settle_seconds': 2.5,
                'shots': []}
        for name, x, y, lx, ly, pitch, lift in shots:
            z = data.ground_z(x, y) + lift
            yaw = math.atan2(ly - y, lx - x)
            tour['shots'].append({'name': name, 'position': [x, y, round(z)], 'yaw': round(yaw, 4),
                                  'pitch': pitch, 'commands': ['render hud off']})
        (out_dir / f'tour_{stem}.yml').write_text(yaml.safe_dump(tour, sort_keys=False))
        print('wrote', out_dir / f'tour_{stem}.yml')


if __name__ == '__main__':
    main()
