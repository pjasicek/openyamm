#!/usr/bin/env python3
"""Copy the accepted Vharakesh paintings to concept/map2/art/ as 1200x800 WebP (the design page picks them up), and
draw the sky-stage strip sky/sky_strip.jpg.

    python3 export_webp.py

ACCEPTED lists the file used for each painting (a second attempt replaces the first where index.md says so).
Square images are letterboxed on near-black so the page's 3:2 frame shows them whole.
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / 'art'
W, H = 1200, 800

ACCEPTED = {
    'atlas_vharakesh': 'map_v2/vharakesh_atlas.png',
    'l01_gap_mouth': 'shelf_a/l01_gap_mouth.png',
    'l02_sulphur_terraces': 'fix_a/l02_sulphur_terraces.png',
    'l03_hellforge': 'shelf_a/l03_hellforge.png',
    'l04_wyrm_cliffs': 'shelf_a/l04_wyrm_cliffs.png',
    'l05_ruins_approach': 'shelf_b/l05_ruins_approach.png',
    'l06_archive_spire': 'shelf_b/l06_archive_spire.png',
    'l07_rib_causeway': 'fix_a/l07_rib_causeway.png',
    'l08_gun_ridges': 'shelf_b/l08_gun_ridges.png',
    'l09_crown_from_pass': 'crown/l09_crown_from_pass.png',
    'l10_demon_gate': 'crown/l10_demon_gate.png',
    'l11_forsaken_palace': 'crown/l11_forsaken_palace.png',
    'l12_brood_throne_descent': 'crown/l12_brood_throne_descent.png',
    'm01_new_ground': 'materials/m01_new_ground.png',
    's1_sky_storm': 'sky/s1_storm.png',
    's2_sky_eclipse': 'sky/s2_eclipse.png',
    's3_sky_cleansed': 'sky/s3_cleansed.png',
    'd08_a_smelting_floor': 'd08/d08_a_smelting_floor.png',
    'd08_b_anvil_hall': 'd08/d08_b_anvil_hall.png',
    'd08_c_capacitor_bay': 'd08/d08_c_capacitor_bay.png',
    'd09_a_roost': 'd09/d09_a_roost.png',
    'd09_b_whelp_warrens': 'd09/d09_b_whelp_warrens.png',
    'd09_c_lava_falls_grotto': 'd09/d09_c_lava_falls_grotto.png',
    'd10_a_coil_well': 'd10_v2/d10_a_coil_well.png',
    'd10_b_relay_room': 'd10/d10_b_relay_room.png',
    'd10_c_chitin_ramp': 'd10/d10_c_chitin_ramp.png',
    'd10_d_storm_crown': 'd10_v2/d10_d_storm_crown.png',
    'd11_a_gate_yard': 'd11_v2/d11_a_gate_yard.png',
    'd11_b_anchor': 'd11/d11_b_anchor.png',
    'd11_c_cradle_hall': 'd11_v2/d11_c_cradle_hall.png',
    'd11_d_portal_dais': 'd11/d11_d_portal_dais.png',
    'd12_a_court_of_horns': 'd12/d12_a_court_of_horns.png',
    'd12_b_bridge_of_fangs': 'd12/d12_b_bridge_of_fangs.png',
    'd12_c_mraals_pit': 'd12/d12_c_mraals_pit.png',
    'd13_a_reactor_heart': 'd13/d13_a_reactor_heart.png',
    'd13_c_bio_forge': 'd13/d13_c_bio_forge.png',
    'd13_d_hive_corridor': 'd13/d13_d_hive_corridor.png',
    'd13_e_shell_crack': 'd13/d13_e_shell_crack.png',
    'd14_a_brood_throne': 'd14/d14_a_brood_throne.png',
    'd14_b_root_nexus': 'd14/d14_b_root_nexus.png',
    'd14_c_tar_fens': 'd14/d14_c_tar_fens.png',
    'd14_d_seam_hall': 'd14/d14_d_seam_hall.png',
}


def fit(im):
    im = im.convert('RGB')
    if abs(im.width / im.height - W / H) < 0.02:
        return im.resize((W, H), Image.LANCZOS)
    k = min(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = Image.new('RGB', (W, H), (12, 10, 12))
    out.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return out


def main():
    ART.mkdir(exist_ok=True)
    for name, src in ACCEPTED.items():
        path = HERE / src
        if not path.exists():
            print('missing', src)
            continue
        fit(Image.open(path)).save(ART / f'{name}.webp', quality=86, method=6)
        print('wrote', ART / f'{name}.webp')
    stages = [HERE / 'sky' / f for f in ('s1_storm.png', 's2_eclipse.png', 's3_cleansed.png')]
    if all(p.exists() for p in stages):
        tw, th, pad = 640, 427, 6
        strip = Image.new('RGB', (3 * tw + 4 * pad, th + 2 * pad), (12, 10, 12))
        for i, p in enumerate(stages):
            strip.paste(Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS), (pad + i * (tw + pad), pad))
        strip.save(HERE / 'sky' / 'sky_strip.jpg', quality=88)
        print('wrote', HERE / 'sky' / 'sky_strip.jpg')


if __name__ == '__main__':
    main()
