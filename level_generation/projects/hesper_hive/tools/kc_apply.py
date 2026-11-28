"""Lane KC phase 2 (H-77): write the Hesper creature palette into the accepted GLBs and install them.

    kc_apply.py build [model ...]      write output/hesper_hive/KC/install/<model> from each project's export
    kc_apply.py install [model ...]    tools/install_model.py --world hesper --root output/hesper_hive/root

The creature projects' exports stay the inputs (never a runtime copy or an installed source). This step owns, for the
models in SKINS, the tier ramps and glow colours of the skins the game binds, so it must be re-run after any of those
projects re-exports a model. What it changes:

- HSD body mask (Drudge, Trooper, Pit Lord, Harvester: one shared skin layout): renormalised so R+G+B sum to one on
  skin texels (smoothstep over the old sum 0.1-0.4; bone, claws, teeth and the painted ember veins stay out). Every
  variant the game does not bind keeps its look: its ramps are refitted to its old composite under the new mask.
- The bound skins get ramps from key colours: hue and chroma from the keys, per-stop luminance from the model's
  reference skin (its first variant) times a gain, so tiers step in value (A mid, B dark, C pale or gilded) on the
  same paint.
- Pit Lord armour (pauldrons, bracers, greaves, horn crest) gains variants pl_a/pl_b/pl_c with a plate mask (bone
  spikes excluded) and per-tier ramps; it follows the body's skin by variant name (WorldFxSystem.cpp).
- Glow (emissive factor) per bound skin: A ember, B yellow-hot, C white-gold; violet only for uniques and bosses.
"""
import io
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
from region_variants import fit_ramps, read_glb, write_glb  # noqa: E402

CREATURES = REPO / 'level_generation/creatures'
OUT = REPO / 'output/hesper_hive/KC/install'
LUMA = np.array([0.2126, 0.7152, 0.0722])

SOURCES = {
    'hh_drudge.glb': 'hh_kreegan_claude', 'hh_kreegan_trooper.glb': 'hh_kreegan_claude',
    'hh_overseer.glb': 'hh_overseer_claude', 'hh_pitlord.glb': 'hh_kreegan_lords_claude',
    'hh_harvester.glb': 'hh_kreegan_lords_claude', 'hh_hound.glb': 'hh_hound_claude',
    'hh_cerberus.glb': 'hh_hound_claude', 'hh_cinderling.glb': 'hh_cinderling_claude',
    'hh_pyregog.glb': 'hh_pyregog_claude', 'hh_brood.glb': 'hh_brood_claude',
    'hh_bile_bloat.glb': 'hh_bile_bloat_claude', 'hh_crawler.glb': 'hh_crawler_claude',
    'hh_gloamer.glb': 'hh_gloamer_claude', 'hh_ashkite.glb': 'hh_ashkite_claude',
    'hh_hellwyrm.glb': 'hh_hellwyrm_claude',  # lane V-C1
    'hh_pitlord_pauldron_l.glb': 'hh_kreegan_lords_claude', 'hh_pitlord_pauldron_r.glb': 'hh_kreegan_lords_claude',
    'hh_pitlord_bracer_l.glb': 'hh_kreegan_lords_claude', 'hh_pitlord_bracer_r.glb': 'hh_kreegan_lords_claude',
    'hh_pitlord_greave_l.glb': 'hh_kreegan_lords_claude', 'hh_pitlord_greave_r.glb': 'hh_kreegan_lords_claude',
    'hh_pitlord_horns.glb': 'hh_kreegan_lords_claude',
    # V-C2-machine (map 2): Kreegan machines and the Lightning Turret
    'hh_lightning_turret.glb': 'hh_machines2_claude', 'hh_siege_turret.glb': 'hh_machines2_claude',
    'hh_bulwark.glb': 'hh_machines2_claude', 'hh_great_cannon.glb': 'hh_machines2_claude',
    'hh_capacitor_column.glb': 'hh_machines2_claude', 'hh_throne_conduit.glb': 'hh_machines2_claude',
}
HSD_MODELS = {'hh_drudge.glb', 'hh_kreegan_trooper.glb', 'hh_pitlord.glb', 'hh_harvester.glb'}
HSD_SUM = (0.1, 0.4)

# Key colours, dark -> light (sRGB). They lean slightly off red so they survive Kreegfall's red sky.
OXBLOOD = ['#1e0606', '#6a1a12', '#c0503a']
CHITIN = ['#060508', '#1a1420', '#3e3448']        # near-black purple chitin everywhere (H-3)
CHARCOAL = ['#0b0a0a', '#2c2826', '#7a706a']
PLUM = ['#1a0a20', '#5a2a68', '#b484c0']
GOLD = ['#1c1204', '#7a5418', '#e8c070']
ASH = ['#161414', '#5a5450', '#c0b4a8']
BRONZE = ['#120a04', '#5a3c1a', '#c09050']
RUST = ['#1e0a04', '#7a3010', '#d87a40']
BONE = ['#2e2620', '#a8987e', '#f4ead4']
SULPHUR = ['#2e1602', '#c06a08', '#ffc840']
BRIMSTONE = ['#3a3008', '#c8b040', '#fff0a0']
VERMILION = ['#2a0804', '#b83410', '#ff7a44']
SOOT = ['#090807', '#24201e', '#6a605a']
BONE_ASH = ['#24201e', '#8a807a', '#dcd2c8']
BRUISE = ['#14081e', '#4e2468', '#a070c8']
TAR = ['#080806', '#2a2a1c', '#7a7a58']
UMBER = ['#120a06', '#4a3018', '#a07a50']
CORPSE = ['#2a2426', '#8e8280', '#dacecc']
MAROON = ['#100406', '#3e1020', '#86384e']
MAUVE = ['#22142a', '#8a6a98', '#d4bce0']      # pale bruise (Brood C)
TAN = ['#2a1a10', '#b0805a', '#f0d0a8']        # pale rust (Hellmaw)
OBSIDIAN = ['#060608', '#24222e', '#646070']    # Hellwyrm plates: graphite with a cold violet cast (V-C1)
GARNET = ['#1e040c', '#6e1430', '#d0506e']      # Hellwyrm membranes: garnet, off the red sky toward magenta (V-C1)
MOLTEN = ['#2a0e02', '#c06010', '#ffd070']      # the Matriarch's molten belly plates (V-C1)
EMBER, YELLOW_HOT, WHITE_GOLD, VIOLET = '#ff6a1a', '#ffc23a', '#fff0c0', '#a060ff'
BILE = '#9eb550'
KREEGAN_GREEN, COLD_WHITE = '#9cff3a', '#d8ecff'  # V-C2-machine: Kreegan energy tech (H-77/H-81); Ancient light (H-82)                                  # H-61's weaker sickly yellow-green

# SKINS[model][variant] = {material-name prefix (or ''): [channel spec per mask channel], 'emissive': hex}
# A channel spec is None (keep the export's ramp) or (keys, gain) on the reference skin's luminance.
K = None
SKINS = {
    'hh_drudge.glb': {'hsd_a': {'': [(OXBLOOD, 1.0), (CHITIN, 1.0), (OXBLOOD, 0.8)], 'emissive': EMBER}},
    'hh_kreegan_trooper.glb': {'hkr_a': {'': [(CHARCOAL, 0.6), (CHITIN, 0.8), (CHARCOAL, 0.5)],
                                         'emissive': YELLOW_HOT}},
    'hh_overseer.glb': {
        'ov_a': {'OV_Body': [(PLUM, 1.25), (BONE, 1.0)], 'OV_Head': [(PLUM, 1.25)],
                 'OV_Equipment': [(GOLD, 1.3), K], 'OV_Sash': [(GOLD, 1.3), K], 'emissive': WHITE_GOLD},
        'ov_vharg': {'OV_Body': [(ASH, 1.0), K], 'OV_Head': [(ASH, 1.0)],
                     'OV_Equipment': [(CHITIN, 1.0), (RUST, 1.0)], 'OV_Sash': [(CHITIN, 1.0), (RUST, 1.0)],
                     'emissive': VIOLET},
    },
    'hh_pitlord.glb': {
        'pl_a': {'': [(BRONZE, 1.0), (CHITIN, 1.0), (BRONZE, 0.8)], 'emissive': EMBER},
        'pl_b': {'': [(BRONZE, 0.45), (CHITIN, 0.7), (BRONZE, 0.4)], 'emissive': YELLOW_HOT},
        'pl_c': {'': [(BRONZE, 1.9), (CHITIN, 1.2), (GOLD, 1.5)], 'emissive': WHITE_GOLD},
        'ty': {'': [(BONE, 2.6), (CHITIN, 1.0), (BONE, 1.8)], 'emissive': VIOLET},
    },
    'hh_harvester.glb': {'hv': {'': [(GOLD, 2.8), (CHITIN, 1.0), (GOLD, 2.0)], 'emissive': VIOLET}},
    'hh_hound.glb': {
        'hound_a': {'': [(RUST, 1.0), (RUST, 1.0)], 'emissive': EMBER},
        'hound_b': {'': [(SOOT, 0.5), (SOOT, 0.45)], 'emissive': YELLOW_HOT},
        'hound_c': {'': [(TAN, 2.6), (TAN, 2.4)], 'emissive': WHITE_GOLD},
    },
    'hh_cerberus.glb': {
        'cerberus': {'': [(SOOT, 0.45), (CHITIN, 0.6)], 'emissive': WHITE_GOLD},
        'three_jaws': {'': [(TAR, 0.4), (TAR, 0.4)], 'emissive': VIOLET},
    },
    'hh_cinderling.glb': {
        'hh_cinderling_a': {'': [(VERMILION, 1.2), K, (VERMILION, 1.1), (VERMILION, 1.0)], 'emissive': EMBER},
        'hh_cinderling_b': {'': [(SOOT, 0.55), K, (SOOT, 0.55), (CHITIN, 0.8)], 'emissive': YELLOW_HOT},
        'hh_cinderling_c': {'': [(BONE_ASH, 2.2), K, (BONE_ASH, 2.2), (SOOT, 1.0)], 'emissive': WHITE_GOLD},
    },
    'hh_pyregog.glb': {
        'hh_pyregog_a': {'': [(SULPHUR, 2.6), K, (SULPHUR, 0.6)], 'emissive': EMBER},
        'hh_pyregog_b': {'': [(SULPHUR, 1.1), K, (SOOT, 0.4)], 'emissive': YELLOW_HOT},
        'hh_pyregog_c': {'': [(BRIMSTONE, 3.4), K, (BONE_ASH, 1.5)], 'emissive': WHITE_GOLD},
        'hh_high_pyre': {'': [(SULPHUR, 1.4), K, (GOLD, 1.6)], 'emissive': VIOLET},
    },
    'hh_brood.glb': {
        'hh_brood_a': {'': [(BRUISE, 1.0), (CHITIN, 1.0), K], 'emissive': EMBER},
        'hh_brood_b': {'': [(BRUISE, 0.28), (CHITIN, 0.45), K], 'emissive': YELLOW_HOT},
        'hh_brood_c': {'': [(MAUVE, 2.4), (BRUISE, 1.2), K]},
        'hh_brood_d': {'': [(BONE, 2.2), (BRUISE, 0.8), K]},
        'hh_brood_mother': {'': [(BRUISE, 1.0), (BONE, 1.6), K]},
    },
    'hh_bile_bloat.glb': {
        'hh_bloat_b': {'': [(MAROON, 0.35), (CHITIN, 0.6), K]},
        'hh_bloat_swollen': {'': [(CORPSE, 1.3), (CHITIN, 1.0), K], 'emissive': VIOLET},
    },
    'hh_crawler.glb': {
        'crawler_a': {'': [(TAR, 2.0), (TAR, 1.5), K, K]},
        'crawler_b': {'': [(TAR, 0.35), (TAR, 0.35), K, K]},
        'crawler_c': {'': [(BONE_ASH, 2.0), (TAR, 1.3), K, K]},
    },
    'hh_gloamer.glb': {
        'gloamer_a': {'Gloamer': [(UMBER, 1.3), K, (['#2a0c02', '#c04a10', '#ffa040'], 1.0)], 'emissive': EMBER},
        'gloamer_b': {'Gloamer': [(UMBER, 0.35), K, (['#2a1a02', '#c08a10', '#ffd050'], 1.0)],
                      'emissive': YELLOW_HOT},
        'gloamer_c': {'Gloamer': [(CORPSE, 2.4), K, K], 'emissive': BILE},
    },
    # V-C2-machine. Lightning Turret (H-82): pale Ancient alloy kept, its grafts read as chitin, white-blue light.
    'hh_lightning_turret.glb': {'lt_b': {'HH_Ancient': [K, (CHITIN, 1.0), K], 'emissive': COLD_WHITE}},
    # Kreegan machines (V-C2.md palette, H-81): chitin near-black purple + bone, sinew maroon, Kreegan green glow;
    # A mid (Siege Turret), B dark (Bulwark), C bone/gilded (Great Cannon); column green glass, conduit Hierarch plum.
    'hh_siege_turret.glb': {'siege_a': {'HM_siege_Body': [(CHITIN, 1.0), (BONE, 1.0), (MAROON, 1.0)],
                                        'emissive': KREEGAN_GREEN}},
    'hh_bulwark.glb': {'bulwark': {'HM_bulwark_Body': [(CHITIN, 0.6), (BONE, 0.6), (MAROON, 0.6)],
                                   'emissive': KREEGAN_GREEN}},
    'hh_great_cannon.glb': {'great_cannon': {'HM_cannon_Body': [(CHITIN, 1.1), (BONE, 1.35), (MAROON, 1.0)],
                                             'emissive': '#6cb82a'}},  # painted rings at half glow (in-game check)
    'hh_capacitor_column.glb': {'capacitor': {'HM_column_Body': [(CHITIN, 1.0), (BONE, 1.0), (MAROON, 1.0)],
                                              'emissive': KREEGAN_GREEN}},
    'hh_throne_conduit.glb': {'conduit': {'HM_conduit_Body': [(PLUM, 0.35), (BONE, 1.0), (MAROON, 0.9)]}},
    # Hellwyrms (V-C1): channels plates, membrane, belly; bone horns, claws and the lava cracks keep the paint.
    'hh_hellwyrm.glb': {
        'hw_a': {'': [(OBSIDIAN, 1.0), (GARNET, 1.0), (UMBER, 0.9)], 'emissive': EMBER},
        'hw_b': {'': [(OBSIDIAN, 0.45), (GARNET, 0.5), (SOOT, 0.5)], 'emissive': YELLOW_HOT},
        'hw_c': {'': [(BONE_ASH, 1.7), (GOLD, 1.3), (BONE_ASH, 1.4)], 'emissive': WHITE_GOLD},
        'hw_matriarch': {'': [(OBSIDIAN, 0.35), (GARNET, 0.7), (MOLTEN, 2.2)], 'emissive': '#ff9a30'},
    },
    'hh_ashkite.glb': {
        'kite_a': {'': [(ASH, 1.6), (ASH, 1.3), K]},
        'kite_b': {'': [(SOOT, 0.5), (RUST, 0.6), K]},
        'kite_c': {'': [(BONE, 1.6), (GOLD, 1.2), K], 'emissive': WHITE_GOLD},
    },
}
# V-C2-demon (map 2): Lancers + the Forgemaster (hh_lancer_claude), Harrowers + Vreth (hh_harrower_claude).
# Bodies carry the shared HSD layout and mask (H-81). Lancers: brass plates on umber-grey flesh, the brass clearly
# yellower and brighter than Pit Lord B's bronze (H-82); the Forgemaster soot flesh, blackened iron, molten seams.
BRASS = ['#1c1406', '#94721e', '#ffe08a']
UMBER_GREY = ['#120e0c', '#4c3e34', '#a89484']
IRON = ['#08070a', '#28232e', '#625a6c']
MOLTEN_SEAM = '#ff7418'
_LANCER_WEAPON = {'Lancer_Resin': [(SOOT, 1.0)], 'Lancer_Ancient': [K], 'Forge_Brass': [(BRONZE, 0.7)],
                  'Forge_Stack': [(IRON, 0.8)]}
LANCER_SKINS = {
    'lancer_a': {'Lancer_Body': [(UMBER_GREY, 1.0), (CHITIN, 1.0), (UMBER_GREY, 0.8)], 'Lancer_Plate': [(BRASS, 1.15)],
                 **_LANCER_WEAPON, 'emissive': EMBER},
    'lancer_b': {'Lancer_Body': [(SOOT, 0.35), (CHITIN, 0.5), (SOOT, 0.3)], 'Lancer_Plate': [(BRASS, 0.3)],
                 **_LANCER_WEAPON, 'emissive': YELLOW_HOT},
    'lancer_c': {'Lancer_Body': [(BONE, 2.8), (CHITIN, 1.0), (BONE, 2.0)], 'Lancer_Plate': [(GOLD, 2.4)],
                 **_LANCER_WEAPON, 'emissive': WHITE_GOLD},
    'forgemaster': {'Lancer_Body': [(SOOT, 0.4), (CHITIN, 0.6), (SOOT, 0.35)], 'Lancer_Plate': [(IRON, 0.8)],
                    **_LANCER_WEAPON, 'Lancer_Resin': [(IRON, 0.6)], 'emissive': MOLTEN_SEAM},
}
for _name in ('hh_lancer.glb', 'hh_forgemaster.glb', 'hh_ion_lance.glb', 'hh_ion_lance_twin.glb',
              'hh_lancer_graft.glb', 'hh_thunder_maul.glb', 'hh_forgemaster_stacks.glb'):
    SOURCES[_name] = 'hh_lancer_claude'
    SKINS[_name] = LANCER_SKINS
HSD_MODELS |= {'hh_lancer.glb', 'hh_forgemaster.glb'}
# Harrowers (H-82): tawny hide with black hunter's stripes (mask channel A), carmine only on cloth; A tawny, B dark
# umber-black with ochre stripes, C pale bone with carmine cloth and gilded edges. Vreth: black hide with ivory
# stripes, ivory/black mantle, violet glow; his blades white-hot. Body channels: flesh, harness, chitin, stripes.
TAWNY = ['#2c2008', '#c09a48', '#fae6a8']  # V-C2b retune (storm capture read red-brown): yellower, lighter
OCHRE = ['#22160a', '#9a6a2c', '#e2b462']
CARMINE = ['#1a0410', '#8a1238', '#e2507c']
UMBER_BLACK = ['#0a0806', '#2a2018', '#6a5848']
WHITE_HOT = '#fff4e0'
_HHW_GEAR = lambda plate, cloth, mantle: {p: [plate, cloth, mantle] for p in ('HHW_Plate', 'HHW_Cloth', 'HHW_Mantle')}
HARROWER_SKINS = {
    'hhw_a': {'HHW_Skin': [(TAWNY, 2.6), (CHITIN, 1.0), (TAWNY, 2.0), (SOOT, 0.08)],
              **_HHW_GEAR((CHITIN, 1.0), (CARMINE, 1.0), K), 'emissive': EMBER},
    'hhw_b': {'HHW_Skin': [(UMBER_BLACK, 0.6), (CHITIN, 0.6), (UMBER_BLACK, 0.5), (OCHRE, 1.3)],
              **_HHW_GEAR((CHITIN, 0.6), (CARMINE, 0.45), K), 'emissive': YELLOW_HOT},
    'hhw_c': {'HHW_Skin': [(BONE, 3.2), (CHITIN, 1.0), (BONE, 2.4), (UMBER, 0.9)],
              **_HHW_GEAR((GOLD, 1.6), (CARMINE, 1.3), K), 'emissive': WHITE_GOLD},
    'hhw_boss': {'HHW_Skin': [(SOOT, 0.45), (CHITIN, 0.6), (SOOT, 0.4), (BONE, 2.4)],
                 **_HHW_GEAR((CHITIN, 0.8), (SOOT, 0.7), (BONE, 2.2)), 'emissive': VIOLET},
}
HARROWER_BLADE_SKINS = {
    'hhw_a': {'HHW_Plate': [K], 'emissive': EMBER},
    'hhw_b': {'HHW_Plate': [(SOOT, 0.6)], 'emissive': YELLOW_HOT},
    'hhw_c': {'HHW_Plate': [(GOLD, 1.6)], 'emissive': WHITE_GOLD},
    'hhw_boss': {'HHW_Plate': [(BONE, 2.2)], 'emissive': WHITE_HOT},
}
for _name in ('hh_harrower.glb', 'hh_harrower_cap_l.glb', 'hh_harrower_cap_r.glb', 'hh_harrower_crest.glb',
              'hh_harrower_trophies.glb', 'hh_vreth_crest.glb', 'hh_vreth_trophies.glb'):
    SOURCES[_name] = 'hh_harrower_claude'
    SKINS[_name] = HARROWER_SKINS
for _name in ('hh_harrower_blade_l.glb', 'hh_harrower_blade_r.glb', 'hh_vreth_blade_l.glb', 'hh_vreth_blade_r.glb'):
    SOURCES[_name] = 'hh_harrower_claude'
    SKINS[_name] = HARROWER_BLADE_SKINS
HSD_MODELS |= {'hh_harrower.glb'}
# V-C2-noble (map 2): Nobles A-C and the court bosses (hh_nobles_claude), the winged body with the Overseer's carried
# layout (mask R flesh, G chitin), carapace mask R gold, G lacquer. Pearl-ash and old gold (H-81/H-82); Xith
# gunmetal-black with a white-gold glow.
PEARL = ['#2e2a28', '#a8a09a', '#f8f2ec']
WHITE_GOLD_METAL = ['#2a2010', '#c8a860', '#fff4d0']
ROSE_CARMINE = ['#2a0812', '#9a2444', '#f07890']
GUNMETAL = ['#0a0c0e', '#3c4248', '#9aa2aa']
_NB = lambda skin, plate, glow: {'NB_Body': [skin, (CHITIN, 1.0)], 'NB_Head': [skin],  # noqa: E731
                                 'NB_Plate': [plate, (CHITIN, 0.8)], 'emissive': glow}
NOBLE_SKINS = {
    'nb_a': _NB((ASH, 3.0), (GOLD, 2.2), EMBER),
    'nb_b': _NB((SOOT, 0.45), (BRONZE, 0.7), YELLOW_HOT),
    'nb_c': _NB((PEARL, 3.4), (WHITE_GOLD_METAL, 2.8), WHITE_GOLD),
    'nb_ssekh': _NB((ROSE_CARMINE, 1.8), (GOLD, 1.5), VIOLET),
    'nb_mraal': _NB((SOOT, 0.7), (IRON, 1.4), VIOLET),
    'nb_xith': _NB((CHARCOAL, 0.8), (GUNMETAL, 1.6), WHITE_GOLD),
    'nb_gatekeeper': _NB((SOOT, 0.45), (BONE, 2.2), VIOLET),
}
SOURCES['hh_noble.glb'] = 'hh_nobles_claude'
SKINS['hh_noble.glb'] = NOBLE_SKINS
# V-C2b (map 2): the Conductor and the Hierarch (hh_noble_bosses_claude), the same winged body (materials
# Noble_Body/Noble_Head: R flesh, G chitin) with their own shell (R gold, G chitin). The Conductor pale lilac with
# white-gold metal and violet glow; the Hierarch plum-black with old gold, `hierarch_dark` (the falter) darker and dimmer.
LILAC = ['#2a2232', '#a490b4', '#f2e8fa']
LILAC_CHITIN = ['#120e18', '#4a3c5a', '#a898bc']
PLUM_BLACK = ['#0c0610', '#341a3c', '#86588e']
SKINS['hh_conductor.glb'] = {'conductor': {
    'Noble_Body': [(LILAC, 2.6), (LILAC_CHITIN, 1.0)], 'Noble_Head': [(LILAC, 2.6)],
    'Conductor_Shell': [(WHITE_GOLD_METAL, 2.0), (LILAC_CHITIN, 1.3)], 'emissive': VIOLET}}
SKINS['hh_hierarch.glb'] = {
    'hierarch': {'Noble_Body': [(PLUM, 0.9), (PLUM_BLACK, 0.8)], 'Noble_Head': [(PLUM, 0.9)],
                 'Hierarch_Shell': [(GOLD, 1.6), (PLUM_BLACK, 0.8)], 'emissive': VIOLET},
    'hierarch_dark': {'Noble_Body': [(PLUM_BLACK, 0.6), (CHITIN, 0.6)], 'Noble_Head': [(PLUM_BLACK, 0.6)],
                      'Hierarch_Shell': [(BRONZE, 0.9), (CHITIN, 0.6)], 'emissive': '#6a3aa0'}}
for _name in ('hh_conductor.glb', 'hh_hierarch.glb'):
    SOURCES[_name] = 'hh_noble_bosses_claude'
# V-C1 (map 2): the Hive Queen (hh_hive_queen_claude). One boss skin; channels flesh, chitin, bone on each of her
# materials (body, head, limbs, the dark death shell over the sac). H-77: the hive's own flesh stays red (the paint's
# ramp), chitin near-black purple, horns/claws/blades bone; her sac and eye glow are her own emission (kept).
SOURCES['hh_hive_queen.glb'] = 'hh_hive_queen_claude'
SKINS['hh_hive_queen.glb'] = {'hh_hive_queen': {
    'QueenBody': [K, (CHITIN, 1.0), (BONE, 1.0)], 'QueenHead': [K, (CHITIN, 1.0), (BONE, 1.0)],
    'QueenLimb': [K, (CHITIN, 1.0), (BONE, 1.0)], 'SacDead': [K, (CHITIN, 1.0), (BONE, 1.0)]}}
PIT_ARMOUR = ['hh_pitlord_pauldron_l.glb', 'hh_pitlord_pauldron_r.glb', 'hh_pitlord_bracer_l.glb',
              'hh_pitlord_bracer_r.glb', 'hh_pitlord_greave_l.glb', 'hh_pitlord_greave_r.glb', 'hh_pitlord_horns.glb']
PIT_ARMOUR_TIERS = {'pl_a': (BRONZE, 1.4), 'pl_b': (CHITIN, 0.45), 'pl_c': (GOLD, 1.6)}


def to_linear(value):
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4)


def to_srgb(value):
    value = np.clip(value, 0, 1)
    return np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - 0.055)


def hex_linear(colour):
    return to_linear(np.array([int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]))


class Doc:
    def __init__(self, path):
        self.json, binary = read_glb(path)
        self.bin = bytearray(binary)

    def image(self, texture_index, mode):
        image = self.json['images'][self.json['textures'][texture_index]['source']]
        view = self.json['bufferViews'][image['bufferView']]
        start = view.get('byteOffset', 0)
        return Image.open(io.BytesIO(bytes(self.bin[start:start + view['byteLength']]))).convert(mode)

    def add_image(self, picture, name):
        buffer = io.BytesIO()
        picture.save(buffer, 'PNG', optimize=True)
        self.bin += b'\0' * (-len(self.bin) % 4)
        self.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.bin),
                                         'byteLength': len(buffer.getvalue())})
        self.bin += buffer.getvalue()
        self.json['images'].append({'name': name, 'bufferView': len(self.json['bufferViews']) - 1,
                                    'mimeType': 'image/png'})
        return len(self.json['images']) - 1

    def replace_image(self, texture_index, picture):
        """Point the texture's image at new PNG bytes (the old view stays unreferenced)."""
        image = self.json['images'][self.json['textures'][texture_index]['source']]
        index = self.add_image(picture, image.get('name', 'image'))
        new = self.json['images'].pop(index)
        image['bufferView'] = new['bufferView']
        image['mimeType'] = 'image/png'

    def variants(self):
        return [v['name'] for v in self.json.get('extensions', {}).get('KHR_materials_variants', {})
                .get('variants', [])]

    def write(self, path):
        write_glb(path, self.json, bytes(self.bin))


def base_name(name):
    return re.sub(r'_LOD\d$', '', name or '')


def keyed_ramp(reference, keys, gain):
    colours = [hex_linear(k) for k in keys]
    stops = []
    for i, stop in enumerate(reference['colors']):
        t = i / 15 * (len(colours) - 1)
        k = min(int(t), len(colours) - 2)
        hue = colours[k] * (1 - (t - k)) + colours[k + 1] * (t - k)
        target = float(np.dot(stop, LUMA)) * gain
        colour = hue * (target / max(float(np.dot(hue, LUMA)), 1e-6))
        colour = colour / max(1.0, colour.max())
        stops.append([round(float(c), 6) for c in colour])
    return {'range': reference['range'], 'colors': stops}


def composite(base, mask, ramps):
    """fs_model.sc's region step (sRGB base and result, linear mask)."""
    colour = to_linear(base)
    lum = colour @ LUMA
    for channel, ramp in enumerate(ramps):
        lo, hi = ramp['range']
        stops = np.asarray(ramp['colors'])
        t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) * 15
        k = np.minimum(np.floor(t).astype(int), 14)
        f = (t - k)[..., None]
        w = mask[..., channel:channel + 1]
        colour = colour * (1 - w) + (stops[k] * (1 - f) + stops[k + 1] * f) * w
    return to_srgb(colour)


def renormalise(mask, count):
    used = mask[..., :count]
    total = used.sum(-1, keepdims=True)
    t = np.clip((total - HSD_SUM[0]) / (HSD_SUM[1] - HSD_SUM[0]), 0, 1)
    out = mask.copy()
    out[..., :count] = used / np.maximum(total, 1e-6) * (t * t * (3 - 2 * t))
    return out


def variant_materials(doc):
    """{variant: [material index]} including every LOD primitive."""
    names = doc.variants()
    found = {name: set() for name in names}
    for mesh in doc.json['meshes']:
        for primitive in mesh['primitives']:
            for mapping in primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                for v in mapping['variants']:
                    found[names[v]].add(mapping['material'])
    return found


def reference_material(doc, material_index):
    """The material the model's first variant uses on the same primitives (same LOD)."""
    for mesh in doc.json['meshes']:
        for primitive in mesh['primitives']:
            mappings = primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
            if any(m['material'] == material_index for m in mappings):
                for m in mappings:
                    if 0 in m['variants']:
                        return m['material']
    return material_index


# Skins a model gains here as copies of one of its own variants (same paint, its own tier ramps below), for a tier the
# export does not carry. Lane V-W: the Crown Cerberus (HH Hound II C, D11's kennels) on the Cerberus body.
EXTRA_VARIANTS = {'hh_cerberus.glb': {'crown_cerberus': ('cerberus', 'CROWN')}}
SKINS['hh_cerberus.glb']['crown_cerberus'] = {'': [(BONE_ASH, 2.4), (CHITIN, 1.0)], 'emissive': WHITE_GOLD}


def add_variant(doc, new, source, tag):
    """A new KHR_materials_variants entry whose materials copy the source variant's (names re-tagged, LODs kept)."""
    names = doc.variants()
    if new in names:
        return
    source_index = names.index(source)
    new_index = len(names)
    doc.json['extensions']['KHR_materials_variants']['variants'].append({'name': new})
    copies = {}
    for mesh in doc.json['meshes']:
        for primitive in mesh['primitives']:
            mappings = primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
            for mapping in list(mappings):
                if source_index not in mapping['variants']:
                    continue
                material = mapping['material']
                if material not in copies:
                    copy = json.loads(json.dumps(doc.json['materials'][material]))
                    copy['name'] = re.sub(r'_[A-Z]+(?=(_LOD\d)?$)', '_' + tag, copy.get('name', ''), count=1)
                    doc.json['materials'].append(copy)
                    copies[material] = len(doc.json['materials']) - 1
                mappings.append({'material': copies[material], 'variants': [new_index]})


def build_body(name, report):
    doc = Doc(CREATURES / SOURCES[name] / 'export' / name)
    for new, (source, tag) in EXTRA_VARIANTS.get(name, {}).items():
        add_variant(doc, new, source, tag)
    materials = doc.json['materials']
    by_variant = variant_materials(doc)
    skins = SKINS.get(name, {})
    ramped = [i for i, m in enumerate(materials) if m.get('extras', {}).get('openyamm_region_ramps')]
    entry = report.setdefault(name, {})
    if name in HSD_MODELS:
        # Refit every unbound variant's LOD0 ramps under the renormalised mask; LOD copies follow by name.
        masks = {}
        for i in ramped:
            texture = materials[i]['extras']['openyamm_region_mask']['index']
            masks.setdefault(texture, []).append(i)
        refits = {}
        for texture, users in masks.items():
            old = np.asarray(doc.image(texture, 'RGBA'), np.float64) / 255
            count = max(len(materials[i]['extras']['openyamm_region_ramps']) for i in users)
            new = renormalise(old, count)
            for i in users:
                material = materials[i]
                variant = next((v for v, ids in by_variant.items() if i in ids), None)
                if variant in skins or material['name'].endswith(tuple(f'_LOD{n}' for n in range(1, 4))):
                    continue
                base_index = material['pbrMetallicRoughness']['baseColorTexture']['index']
                base = np.asarray(doc.image(base_index, 'RGB').resize(old.shape[1::-1], Image.BILINEAR),
                                  np.float64) / 255
                ramps = material['extras']['openyamm_region_ramps']
                target = composite(base, old, ramps)
                fitted, errors = [], {}
                for channel, ramp in enumerate(ramps):
                    weight = new[..., channel]
                    if (weight >= 0.9).sum() < 100:
                        fitted.append(ramp)
                        continue
                    result, fit_report = fit_ramps(base, {'t': target}, weight)
                    fitted.append(result['t'])
                    errors['RGBA'[channel]] = fit_report['t']
                refits[material['name']] = fitted
                entry.setdefault('refit', {})[material['name']] = errors
            doc.replace_image(texture, Image.fromarray(np.clip(new * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA'))
        for i in ramped:
            if base_name(materials[i]['name']) in refits:
                materials[i]['extras']['openyamm_region_ramps'] = refits[base_name(materials[i]['name'])]
        entry['mask'] = f'HSD renormalised (sum {HSD_SUM[0]}-{HSD_SUM[1]})'
    for variant, spec in skins.items():
        for i in sorted(by_variant[variant]):
            material = materials[i]
            ramps = material.get('extras', {}).get('openyamm_region_ramps')
            if ramps:
                reference = materials[reference_material(doc, i)]['extras']['openyamm_region_ramps']
                prefix = next((p for p in spec if p != 'emissive' and material['name'].startswith(p)), None)
                if prefix is not None:
                    channels = spec[prefix]
                    material['extras']['openyamm_region_ramps'] = [
                        ramp if c >= len(channels) or channels[c] is None
                        else keyed_ramp(reference[c], *channels[c]) for c, ramp in enumerate(ramps)]
            if 'emissive' in spec and material.get('emissiveFactor') and any(material['emissiveFactor']):
                material['emissiveFactor'] = [round(float(c), 5) for c in hex_linear(spec['emissive'])]
        entry.setdefault('skins', []).append(variant)
    OUT.mkdir(parents=True, exist_ok=True)
    doc.write(OUT / name)


def plate_mask(base):
    """Armour plates (plum-red chitin) in, bone spikes and horn out: bone is bright and warm-yellow."""
    rgb = np.asarray(base, np.float64) / 255
    lum = to_linear(rgb) @ LUMA
    yellow = (rgb[..., 1] - rgb[..., 2]) / np.maximum(rgb.max(-1), 1e-3)
    bone = np.clip((lum - 0.12) / 0.12, 0, 1) * np.clip((yellow - 0.05) / 0.15, 0, 1)
    return np.clip(1 - bone * 1.5, 0, 1)


def build_armour(name, report):
    doc = Doc(CREATURES / SOURCES[name] / 'export' / name)
    if doc.variants():
        raise ValueError(f'{name} already has variants')
    materials = doc.json['materials']
    variants = list(PIT_ARMOUR_TIERS)
    doc.json.setdefault('extensions', {})['KHR_materials_variants'] = {'variants': [{'name': v} for v in variants]}
    used = doc.json.setdefault('extensionsUsed', [])
    if 'KHR_materials_variants' not in used:
        used.append('KHR_materials_variants')
    cache = {}
    for mesh in doc.json['meshes']:
        for primitive in mesh['primitives']:
            index = primitive['material']
            if index not in cache:
                source = materials[index]
                base_texture = source['pbrMetallicRoughness']['baseColorTexture']['index']
                base = doc.image(base_texture, 'RGB')
                mask = plate_mask(base)
                lum = (to_linear(np.asarray(base, np.float64) / 255) @ LUMA)[mask > 0.9]
                lo, hi = (float(v) for v in np.percentile(lum, [2, 98]))
                reference = {'range': [round(lo, 6), round(hi, 6)],
                             'colors': [[lo + (hi - lo) * i / 15] * 3 for i in range(16)]}
                rgba = np.zeros(mask.shape + (4,))
                rgba[..., 0] = mask
                image = doc.add_image(Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA'),
                                      f'{source["name"]}_region_mask')
                doc.json['textures'].append({'source': image, 'sampler': doc.json['textures'][base_texture]
                                             .get('sampler', 0)})
                mask_texture = len(doc.json['textures']) - 1
                ids = []
                for tier, (keys, gain) in PIT_ARMOUR_TIERS.items():
                    material = json.loads(json.dumps(source))
                    material['name'] = f'{source["name"]}_{tier[-1].upper()}'
                    extras = material.setdefault('extras', {})
                    extras['openyamm_region_mask'] = {'index': mask_texture}
                    extras['openyamm_region_ramps'] = [keyed_ramp(reference, keys, gain)]
                    materials.append(material)
                    ids.append(len(materials) - 1)
                cache[index] = ids
                report.setdefault(name, {})['plate_mask'] = round(float((mask > 0.5).mean()), 3)
            ids = cache[index]
            primitive['material'] = ids[0]
            primitive.setdefault('extensions', {})['KHR_materials_variants'] = {
                'mappings': [{'material': m, 'variants': [v]} for v, m in enumerate(ids)]}
    OUT.mkdir(parents=True, exist_ok=True)
    doc.write(OUT / name)


def main():
    action, names = sys.argv[1], sys.argv[2:] or list(SKINS) + PIT_ARMOUR
    if action == 'build':
        report = {}
        for name in names:
            (build_armour if name in PIT_ARMOUR else build_body)(name, report)
            print('BUILT', name, flush=True)
        (OUT / 'report.json').write_text(json.dumps(report, indent=1))
    elif action == 'install':
        for name in names:
            subprocess.run([sys.executable, str(REPO / 'tools/install_model.py'), str(OUT / name), '--world', 'hesper',
                            '--root', str(REPO / 'output/hesper_hive/root')], check=True, cwd=REPO)
            print('INSTALLED', name, flush=True)


if __name__ == '__main__':
    main()
