# Hesper UI art (lane T)

Made by `art/tools/hh_ui.py` (Codex image generation with the concept paintings as references; prompts in
`state.json`). Raw returns in `raw/`, masters in `finished/`, ready-to-install files in `install/icons_x2/`.

## Boss equipment

The three original inventory icons are `hh_collar`, `hh_crown` and `hh_fang`. The crown's master also supplies its four fitted paper-doll variants through `../tools/hh_crown_worn.py`. On the ground the crown and the collar use their actual monster attachments. Ashjaw's ring uses the Hound's upper canine and a blackened bone shank with a metal bezel. `../tools/hh_fang_geometry.py` assembles it. `../tools/hh_fang_paint.py` reads the approved five-view sheet in `finished/hh_fang_painted_views.png` and projects colour, normal and metallic-roughness onto the 674-triangle model. `../tools/hh_ember.py` builds the ground Ember from its icon relief.

## Install (lane W)

Copy `install/icons_x2/*.png` into the root's `worlds/hesper/icons_x2/` (x2 HUD/icon tier, 0644, lowercase names).

| File | Size | Use |
| --- | --- | --- |
| `hh_cinder.png` | 1024×1024 | Native Cinder Reach minimap and journal map, generated from the installed Studio terrain and buildings by `maps/cinder/tools/minimap.py` |
| `hh_load_cinder.png` | 1280x960 | loading screen: the Gate Mesa ring over Cinder Reach (outdoor maps) |
| `hh_load_hive.png` | 1280x960 | loading screen: a hive nave with a jaw gate (D01, D02, D05) |
| `hh_load_derelict.png` | 1280x960 | loading screen: the Derelict's split hull overgrown by flesh (D03) |
| `hh_web_planet_hesper.png` | 256x256 RGBA | star chart: Hesper (lava-veined, violet clouds), transparent outside the disc (lane E's `icon`) |
| `hh_web_planet_hesper_cleansed.png` | 256x256 RGBA | star chart: Hesper cleansed (cooled ash and dusk-gold rim), for `cleared_qbit` |
| `hh_web_planet_locked.png` | 256x256 RGBA | star chart: an unreached signal (dark disc, thin crescent, faint amber signal rings) |
| `npc6001.png` | 126x146 | The Lantern in follower dialogue, an Ancient alloy shell around a blue eye against volcanic rock |
| `hh_collar.png`, `hh_crown.png`, `hh_fang.png` | 70×150, 92×120, 60×60 RGBA | The three boss relics. The original transparent sheet is `raw/hh_boss_relics_v1.png`. |
| `hh_ember.png` | 48x54 RGBA | A single split ember with a glowing orange core, fitted to the Crucible Ember inventory cell |

`world.yml` assigns each map its destination painting through `mapLoadingScreens`. Cinder Reach shows the Gate Mesa
ring. The Crucible, Kennels and Hall of Sins show the hive nave. The Derelict shows the split hull. The world's
`loadingScreens` list supplies a page when the destination map is unknown. The lower fifth of each picture stays
dark for the progress bar.

The progress bar's frame is part of the picture, as on MM7's and MM8's pages: the engine draws only the blue segments
(engine `loadprog`, 640x480 (173, 459), 299x14). `finished/hh_load_*.png` are the bare paintings;
`hh_ui.py frame` paints the bone frame (a vertebra-jointed rail with a horn at each end and a dark chitin well, 5 px
of well around the segments) and writes `install/icons_x2/hh_load_*.png`. Run it again after any `finish` of a
loading page (lane LF, 2026-11-28).

The native Web selects the cooled planet art from the cleared QBit and draws the signal icon in its locked state.

## Ash fall

The engine draws ash as procedural shader flakes (`engine/rendering/weather/weather.yml` `flakes.ash`: colour, size,
sway, haze); no texture is needed for it. `finished/hh_ash_flakes.png` (256x128: four torn ash shards above four
ember sparks, white-ish so the colour tints them) is there if lane E wants sprite flakes or rising embers; otherwise
unused. Cinder Reach's ash: weather.yml `maps: {hh_cinder.odm: {ash: 100}}` (lane E's format, W installs).

## Native review

The six native Town Portal and star chart captures are in `output/hesper_hive/E/real_captures/`.

## Implants

Made by `art/tools/hh_implants_art.py` (Codex sheet `raw/hh_implants_icons_v2.png` with the boss relics and the
concept kit as references; button `raw/hh_implants_button_v1.png` with the magnifier, chest and spell orb as
references; prompts in `state.json` under `hh_implants_*`). The second set of four is `hh_implants_art.py icons2
--version 5` (2x2 Codex sheet `raw/hh_implants_icons2_v5.png` with the accepted nine-icon sheet, the boss relics and
the concept kit as references; the soul wick's plum spindle is darkened to black chitin in post, flame kept). Review
sheets: `finished/implants_sheet.png` (nine, button, body) and `finished/implants_sheet2.png` (all thirteen, 1x and
2x); 1:1 masters in `finished/hh_implant_<key>_master.png` and `finished/obsidian_action_implants_master.png`.

| File | Size | Use |
| --- | --- | --- |
| `install/icons_x2/hh_implant_ember_lattice.png` | 59x60 RGBA | black chitin dermal mesh with ember seams (fire resistance) |
| `install/icons_x2/hh_implant_chitin_graft.png` | 58x60 RGBA | curved plum chitin plate with bone hooks (armour) |
| `install/icons_x2/hh_implant_ichor_filter.png` | 60x59 RGBA | oxblood sac in an alloy cage (poison) |
| `install/icons_x2/hh_implant_kreegan_heart.png` | 48x60 RGBA | chitin-shelled red heart (regeneration) |
| `install/icons_x2/hh_implant_rage_gland.png` | 52x60 RGBA | swollen ember-lit gland (might) |
| `install/icons_x2/hh_implant_neural_loom.png` | 60x60 RGBA | violet filament net on an alloy node (mind) |
| `install/icons_x2/hh_implant_reflex_mesh.png` | 56x60 RGBA | alloy vertebrae with blue light (recovery) |
| `install/icons_x2/hh_implant_hunters_eye.png` | 60x53 RGBA | amber slit eye in an alloy ring (accuracy) |
| `install/icons_x2/hh_implant_hive_whisper.png` | 55x60 RGBA | horned chitin crown-node, violet core (all stats) |
| `install/icons_x2/hh_implant_soul_wick.png` | 32x60 RGBA | black chitin spindle with a violet-blue soul flame (spell point regeneration) |
| `install/icons_x2/hh_implant_blood_siphon.png` | 54x60 RGBA | oxblood bladder in a bone-and-alloy frame with a needle (life leech) |
| `install/icons_x2/hh_implant_mirror_carapace.png` | 54x60 RGBA | mirror-polished plum chitin plate, silver sheen (reflects missiles) |
| `install/icons_x2/hh_implant_kinetic_coil.png` | 55x60 RGBA | alloy coil on a chitin core with cold blue sparks (projectile speed) |
| `assets_source/engine/icons_x2/obsidian_action_implants.png` | 256x256 RGBA | overlay toggle beside the magnifier: obsidian heart socket in brass, blue core, braided cables; fitted to the magnifier's alpha box height and centre |
| `assets_source/engine/icons_x2/obsidian_implants_body.png` | 352x690 RGBA | the overlay's backdrop (`hh_implants_art.py body`, procedural): faint engraved front-view body, socket seats, heart, spine, brass leaders to the side sockets; socket interiors and the button corner left empty |

The Hesper icons install with the world like the others; the two engine PNGs are cooked to
`assets_dev/engine/icons_x2/*.oytex` by `tools/cook_ui_textures.py`.

## Map 2, Vharakesh (lane V-T)

| File | Size | Use (`world.yml` `mapLoadingScreens`) |
| --- | --- | --- |
| `hh_load_vharakesh.png` | 1280x960 | `hh_vharakesh.odm`: sulphur terraces, the shield dome under the black sun, green lightning |
| `hh_load_forge.png` | 1280x960 | `hh_d08.blv`: the Hellforge's chitin hall with molten channels |
| `hh_load_roost.png` | 1280x960 | `hh_d09.blv`: the Roost's lava falls and the sleeping wyrm |
| `hh_load_spire.png` | 1280x960 | `hh_d10.blv`: the Storm Spire on its rib causeway |
| `hh_load_crown.png` | 1280x960 | `hh_d11.blv`, `hh_d12.blv`: the Demon Gate's vortex in the Crown |
| `hh_load_brood.png` | 1280x960 | `hh_d13.blv`, `hh_d14.blv`: the deep hive and the brood throne |
| `hhwinbg.png` | 1280x960 | the completion certificate (H-79): MM6's layout, "HESPER" plaque, faded sepia of cleansed Hesper (o06) |

Certificate: `certificate/` (BRIEF.md, run_codex.sh, two Codex candidates in `raw/`; chosen b, the paler text zone:
mean 224.8, std 12.3 against a's 221.7, 14.8). `certificate/completion_block.yml` is the `completion` block for
`world/world.yml` (lane V-W adds it): qbit 120060, art `hhwinbg`, layout as MM6's and Xeen's.
