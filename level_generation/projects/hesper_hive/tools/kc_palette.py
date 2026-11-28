"""Lane KC: Hesper creature palette proposal -> per-descriptor ramp overrides for kc_pose.py (--proposal).

    kc_palette.py proposal <out.json>   the proposed palette (PALETTE below)
    kc_palette.py maskdebug <out.json>  every region channel in a flat signal colour (R cyan, G green, B blue, A yellow)

A ramp is written from key colours: the 16 stops follow the key colours' hue and saturation (interpolated in linear
light from dark to light) while each stop keeps the luminance of the accepted ramp it replaces times `gain`. So the
texture's value structure (and with it its detail) stays exactly as accepted, only hue and chroma move, and `gain`
moves value deliberately (ash darker, bone lighter). The region's luminance range is kept.
"""
import json
from pathlib import Path
import struct
import sys

import numpy as np

REPO = Path(__file__).resolve().parents[4]
SOURCE = REPO / 'output/hesper_hive/assets_source/worlds/hesper/models'
LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_linear(hex_colour):
    value = np.array([int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4)


def read_json(path):
    data = path.read_bytes()
    size = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + size])


def variant_materials(model, skin):
    """{material name: material json} of the LOD0 materials a skin selects, ramped or not."""
    document = read_json(SOURCE / model)
    variants = [v['name'] for v in document.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    if skin not in variants:
        return {}
    index = variants.index(skin)
    found = {}
    for mesh in document['meshes']:
        for primitive in mesh['primitives']:
            for mapping in primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if index in mapping['variants']:
                    material = document['materials'][mapping['material']]
                    if 'LOD' not in material.get('name', ''):
                        found[material['name']] = material
    return found


def keyed_ramp(old, keys, gain=1.0, floor=0.0):
    """16 stops with the keys' chroma and the old stops' luminance x gain. keys: hex colours dark -> light."""
    colours = [to_linear(k) for k in keys]
    stops = []
    for i, stop in enumerate(old['colors']):
        t = i / 15 * (len(colours) - 1)
        k = min(int(t), len(colours) - 2)
        hue = colours[k] * (1 - (t - k)) + colours[k + 1] * (t - k)
        target = max(float(np.dot(stop, LUMA)) * gain, floor)
        lum = float(np.dot(hue, LUMA))
        colour = hue * (target / lum) if lum > 1e-6 else np.full(3, target)
        # Keep in gamut without shifting the hue more than needed.
        top = colour.max()
        if top > 1:
            colour = colour / top
        stops.append([round(float(c), 5) for c in colour])
    return {'range': old['range'], 'colors': stops}


def flat_ramp(old, hex_colour):
    colour = to_linear(hex_colour)
    return {'range': old['range'], 'colors': [[round(float(c * (0.25 + 0.75 * i / 15)), 5) for c in colour]
                                              for i in range(16)]}


# descriptor -> (model, skin)
ACTORS = {
    'HH Kreegan A': ('hh_drudge.glb', 'hsd_a'), 'HH Kreegan B': ('hh_kreegan_trooper.glb', 'hkr_a'),
    'HH Kreegan C': ('hh_overseer.glb', 'ov_a'), 'HH Kennelmaster Vharg': ('hh_overseer.glb', 'ov_vharg'),
    'HH Pit Lord A': ('hh_pitlord.glb', 'pl_a'), 'HH Pit Lord B': ('hh_pitlord.glb', 'pl_b'),
    'HH Pit Lord C': ('hh_pitlord.glb', 'pl_c'), 'HH Ossuary Tyrant': ('hh_pitlord.glb', 'ty'),
    'HH Sin-Harvester': ('hh_harvester.glb', 'hv'),
    'HH Hound A': ('hh_hound.glb', 'hound_a'), 'HH Hound B': ('hh_hound.glb', 'hound_b'),
    'HH Hound C': ('hh_hound.glb', 'hound_c'), 'HH Ashjaw': ('hh_hound.glb', 'ashjaw'),
    'HH Hound D': ('hh_cerberus.glb', 'cerberus'), 'HH Three-Jaws': ('hh_cerberus.glb', 'three_jaws'),
    'HH Cinderling A': ('hh_cinderling.glb', 'hh_cinderling_a'),
    'HH Cinderling B': ('hh_cinderling.glb', 'hh_cinderling_b'),
    'HH Cinderling C': ('hh_cinderling.glb', 'hh_cinderling_c'),
    'HH Crucible Mother': ('hh_cinderling.glb', 'hh_crucible_mother'),
    'HH Pyre-Gog A': ('hh_pyregog.glb', 'hh_pyregog_a'), 'HH Pyre-Gog B': ('hh_pyregog.glb', 'hh_pyregog_b'),
    'HH Pyre-Gog C': ('hh_pyregog.glb', 'hh_pyregog_c'), 'HH High Pyre': ('hh_pyregog.glb', 'hh_high_pyre'),
    'HH Brood A': ('hh_brood.glb', 'hh_brood_a'), 'HH Brood B': ('hh_brood.glb', 'hh_brood_b'),
    'HH Brood C': ('hh_brood.glb', 'hh_brood_c'), 'HH Brood D': ('hh_brood.glb', 'hh_brood_d'),
    'HH Brood Mother': ('hh_brood.glb', 'hh_brood_mother'),
    'HH Bile Bloat A': ('hh_bile_bloat.glb', 'hh_bloat_a'), 'HH Bile Bloat B': ('hh_bile_bloat.glb', 'hh_bloat_b'),
    'HH Bile Bloat C': ('hh_bile_bloat.glb', 'hh_bloat_c'),
    'HH The Swollen': ('hh_bile_bloat.glb', 'hh_bloat_swollen'),
    'HH Gullet Maw': ('hh_gullet_maw.glb', 'hh_gullet_maw'),
    'HH Crawler A': ('hh_crawler.glb', 'crawler_a'), 'HH Crawler B': ('hh_crawler.glb', 'crawler_b'),
    'HH Crawler C': ('hh_crawler.glb', 'crawler_c'),
    'HH Gloamer A': ('hh_gloamer.glb', 'gloamer_a'), 'HH Gloamer B': ('hh_gloamer.glb', 'gloamer_b'),
    'HH Gloamer C': ('hh_gloamer.glb', 'gloamer_c'),
    'HH Ashkite A': ('hh_ashkite.glb', 'kite_a'), 'HH Ashkite B': ('hh_ashkite.glb', 'kite_b'),
    'HH Ashkite C': ('hh_ashkite.glb', 'kite_c'),
    'HH Machine A': ('hh_drone_corrupt.glb', 'hdr_a'), 'HH Machine B': ('hh_sentinel_corrupt.glb', 'sentinel_a'),
    'HH Machine C': ('hh_sentinel_corrupt.glb', 'sentinel_b'),
}

# The proposal. Per descriptor: per material-name prefix (matched with startswith, '' = every ramped material of the
# skin), a list per region channel: None keeps the accepted ramp, or (keys, gain). 'emissive' replaces the factor of
# every emissive material of the skin. Filled in by the proposal step.
#
# Key colours, dark -> light (sRGB). No daylight pastels; cold blue stays with the Ancient machines; the sickly
# yellow-green stays the brood bile (H-61), so no skin is green.
OXBLOOD = ['#1c0505', '#5e1410', '#b04a3c']
CHARCOAL = ['#0c0b0b', '#2e2a2a', '#7a706a']
ASH = ['#141212', '#4a4542', '#a49a90']
PLUM = ['#160818', '#4a1e52', '#a070a8']
GOLD = ['#1a1004', '#6a4a14', '#d8b060']
BRONZE = ['#0e0906', '#3e2c1a', '#a07a4c']
RUST = ['#1a0904', '#6a2a10', '#c0683a']
OBSIDIAN = ['#08060c', '#22182e', '#6a5a7e']
BONE = ['#2a2420', '#9a8e7c', '#f0e6d0']
SULPHUR = ['#2a1404', '#b0600c', '#ffc040']
BRIMSTONE = ['#201a04', '#8a7a14', '#e8d860']
VERMILION = ['#240604', '#a02a10', '#f07040']
OLIVE = ['#0e1006', '#3a3e16', '#9aa050']
BRUISE = ['#12081a', '#46205a', '#9a6ab0']
UMBER = ['#100a06', '#3e2816', '#8a6a48']
TAR = ['#060606', '#1a1c18', '#5a5c48']
CORPSE = ['#2a2224', '#8a7a78', '#d8c8c0']
ROSE = ['#1a0610', '#6a1c3a', '#d07090']

# Mask rebuild for the HSD body (soft weights summing to about 0.76 on the skin): renormalise R+G+B to one where
# the texel is mostly skin (smoothstep over this sum range), so the caste colour replaces the red instead of tinting it.
HSD = (0.1, 0.4)
PIT_ARMOUR = ('pl_pauldron', 'pl_bracer', 'pl_greave')

PALETTE = {
    # Kreegan castes: A oxblood, B ash-charcoal with ember seams, C plum-violet with tarnished gold; Vharg ash-grey.
    # The HSD mask (Drudge, Trooper, Pit Lords, Harvester) splits the skin over R flesh, G chitin and B crevices with
    # soft weights, so a caste colour goes on all three channels or the old red shows through.
    'HH Kreegan A': {'mask_normalise': HSD, 'regions': {'': [(OXBLOOD, 0.9), (OXBLOOD, 0.9), (OXBLOOD, 0.9)]}},
    'HH Kreegan B': {'mask_normalise': HSD, 'regions': {'': [(CHARCOAL, 0.8), (CHARCOAL, 0.8), (CHARCOAL, 0.8)]}, 'emissive': '#ff7418'},
    'HH Kreegan C': {'regions': {'OV_Body': [(PLUM, 1.0)], 'OV_Head': [(PLUM, 1.0)],
                                 'OV_Equipment': [(GOLD, 1.1)], 'OV_Sash': [(GOLD, 1.1)]},
                     'emissive': '#ffb444'},
    'HH Kennelmaster Vharg': {'regions': {'OV_Body': [(ASH, 0.9)], 'OV_Head': [(ASH, 0.9)],
                                          'OV_Equipment': [(CHARCOAL, 0.8), (RUST, 1.0)],
                                          'OV_Sash': [(CHARCOAL, 0.8), (RUST, 1.0)]},
                              'emissive': '#ff6a18'},
    # Pit Lords: bronze-black, rust-iron, obsidian-violet; Tyrant bone-white, Harvester gilded.
    # Pit Lords show more armour than skin: the bound armour needs its own whole-material ramp (a new mask on the armour textures).
    'HH Pit Lord A': {'mask_normalise': HSD, 'regions': {'': [(BRONZE, 0.9), (BRONZE, 0.9), (BRONZE, 0.9)]},
                      'parts': {p: (CHARCOAL, 0.8) for p in PIT_ARMOUR}},
    'HH Pit Lord B': {'mask_normalise': HSD, 'regions': {'': [(RUST, 1.0), (RUST, 1.0), (RUST, 1.0)]},
                      'parts': {p: (BRONZE, 1.2) for p in PIT_ARMOUR}},
    'HH Pit Lord C': {'mask_normalise': HSD, 'regions': {'': [(OBSIDIAN, 0.9), (OBSIDIAN, 0.9), (OBSIDIAN, 0.9)]},
                      'parts': {p: (GOLD, 1.3) for p in PIT_ARMOUR}, 'emissive': '#ffd27a'},
    'HH Ossuary Tyrant': {'mask_normalise': HSD, 'regions': {'': [(BONE, 2.2), (BONE, 2.0), (BONE, 1.6)]}},
    'HH Sin-Harvester': {'mask_normalise': HSD, 'regions': {'': [(GOLD, 1.5), (GOLD, 1.3), (GOLD, 1.0)]}},
    # Hounds: ash-dun, soot-black with ember, rust with yellow-hot; Cerberus black-violet; Three-Jaws tar-black, gold.
    # The hound mask splits the hide between R (paler) and G (main) with weights summing to one: both get the hue.
    'HH Hound A': {'regions': {'': [(ASH, 1.4), (ASH, 1.4)]}},
    'HH Hound B': {'regions': {'': [(CHARCOAL, 0.5), (CHARCOAL, 0.6)]}, 'emissive': '#ff6a10'},
    'HH Hound C': {'regions': {'': [(RUST, 0.8), (RUST, 0.9)]}, 'emissive': '#ffb020'},
    'HH Hound D': {'regions': {'': [(OBSIDIAN, 0.8), (OBSIDIAN, 0.9)]}},
    'HH Three-Jaws': {'regions': {'': [(TAR, 0.45), (TAR, 0.5)]}, 'emissive': '#ffd870'},
    # Cinderlings: vermilion imp, soot imp, ash-pale imp (ember channel kept).
    'HH Cinderling A': {'regions': {'': [(VERMILION, 1.0), None, (VERMILION, 1.0), (VERMILION, 0.9)]}},
    'HH Cinderling B': {'regions': {'': [(CHARCOAL, 0.6), None, (CHARCOAL, 0.6), (RUST, 1.0)]}},
    'HH Cinderling C': {'regions': {'': [(ASH, 2.4), None, (ASH, 2.4), (CHARCOAL, 1.0)]}},
    # Pyre-Gogs: sulphur-orange on charred plates, brimstone on bronze, ash on obsidian; High Pyre gilded plates.
    'HH Pyre-Gog A': {'regions': {'': [(SULPHUR, 2.2), None, (CHARCOAL, 0.8)]}},
    'HH Pyre-Gog B': {'regions': {'': [(BRIMSTONE, 2.4), None, (BRONZE, 1.0)]}},
    'HH Pyre-Gog C': {'regions': {'': [(ASH, 1.3), None, (OBSIDIAN, 1.0)]}},
    'HH High Pyre': {'regions': {'': [None, None, (GOLD, 1.3)]}},
    # Brood: amber-umber, bruise on obsidian, olive on tar, bone on olive; Mother bruise with bone carapace.
    'HH Brood A': {'regions': {'': [(RUST, 1.0), (UMBER, 1.0)]}},
    'HH Brood B': {'regions': {'': [(BRUISE, 1.0), (OBSIDIAN, 1.0)]}},
    'HH Brood C': {'regions': {'': [(OLIVE, 1.0), (TAR, 1.0)]}},
    'HH Brood D': {'regions': {'': [(BONE, 2.0), (OLIVE, 1.2)]}},
    'HH Brood Mother': {'regions': {'': [(BRUISE, 1.0), (BONE, 1.3)]}},
    # Bile Bloats: A liver kept, B bruise on tar, C khaki kept, the Swollen corpse-pale.
    'HH Bile Bloat B': {'regions': {'': [(BRUISE, 1.0), (TAR, 1.0)]}},
    'HH The Swollen': {'regions': {'': [(CORPSE, 1.0), (BRUISE, 1.0)]}},
    'HH Gullet Maw': {'regions': {'': [(ROSE, 1.4), (TAR, 1.0)]}},
    # Crawlers: bruise-violet, brimstone, tar plates (acid kept).
    'HH Crawler A': {'regions': {'': [(BRUISE, 1.0), (BRUISE, 0.8)]}},
    'HH Crawler B': {'regions': {'': [(BRIMSTONE, 1.3), (RUST, 1.0)]}},
    'HH Crawler C': {'regions': {'': [(TAR, 1.0), (TAR, 0.8)]}},
    # Gloamers: umber, tar, corpse-pale host (green veins kept).
    'HH Gloamer A': {'regions': {'Gloamer': [(UMBER, 1.0)]}},
    'HH Gloamer B': {'regions': {'Gloamer': [(TAR, 0.8)]}},
    'HH Gloamer C': {'regions': {'Gloamer': [(CORPSE, 3.0)]}},
    # Ashkites: ash-grey, soot with oxblood wings, bone with plum wings.
    'HH Ashkite A': {'regions': {'': [(ASH, 1.4), (ASH, 1.1)]}},
    'HH Ashkite B': {'regions': {'': [(CHARCOAL, 0.8), (OXBLOOD, 1.0)]}},
    'HH Ashkite C': {'regions': {'': [(BONE, 1.2), (PLUM, 1.0)]}},
}


def part_materials(names):
    """Attachment materials without variants, by name (bound armour, weapons), for 'parts' previews."""
    found = {}
    for path in sorted(SOURCE.glob('*.glb')):
        for material in read_json(path)['materials']:
            if material.get('name') in names:
                found[material['name']] = material
    return found


def build(palette):
    out = {}
    for descriptor, spec in palette.items():
        model, skin = ACTORS[descriptor]
        materials = variant_materials(model, skin)
        materials.update(part_materials(set(spec.get('parts', {}))))
        entry = {}
        for name, material in materials.items():
            ramps = material.get('extras', {}).get('openyamm_region_ramps')
            override = {}
            for prefix, regions in spec.get('regions', {}).items():
                if ramps and name.startswith(prefix):
                    new = []
                    for channel, ramp in enumerate(ramps):
                        change = regions[channel] if channel < len(regions) else None
                        new.append(ramp if change is None else keyed_ramp(ramp, *change))
                    override['ramps'] = new
                    break
            for prefix, (keys, gain) in spec.get('parts', {}).items():
                if not ramps and name.startswith(prefix):
                    override['hue'] = {'keys': keys, 'gain': gain}
            if override and 'mask_normalise' in spec:
                override['mask_normalise'] = spec['mask_normalise']
            if 'emissive' in spec and material.get('emissiveFactor') and any(material['emissiveFactor']):
                override['emissive'] = [float(c) for c in to_linear(spec['emissive'])]
            if override:
                entry[name] = override
        out[descriptor] = entry
    return out


def maskdebug():
    signal = ['#20ffff', '#20ff20', '#2040ff', '#ffff20']
    out = {}
    for descriptor, (model, skin) in ACTORS.items():
        entry = {}
        for name, material in variant_materials(model, skin).items():
            ramps = material.get('extras', {}).get('openyamm_region_ramps')
            if ramps:
                entry[name] = {'ramps': [flat_ramp(r, signal[i]) for i, r in enumerate(ramps)]}
        out[descriptor] = entry
    return out


if __name__ == '__main__':
    mode, target = sys.argv[1], Path(sys.argv[2])
    result = maskdebug() if mode == 'maskdebug' else build(PALETTE)
    target.write_text(json.dumps(result, indent=1))
    print('WROTE', target, len(result), 'descriptors')
