# Xeen model remake, part B: rebinds and skins (agent `xr-rebind-b`, 2026-12-01)

R7–R10 and T1–T2 of [MODEL_REMAKE_PLAN.md](../../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §3–§4, under the run's
[brief](../../xeen_model_audit_20261130/REMAKE_BRIEF.md). No Meshy: every change is a Xeen copy of an installed body
with new `KHR_materials_variants` skins (the lane-S route of [../README.md](../README.md)), installed with
`tools/install_model.py --world xeen` and bound with targeted edits of `actors.yml`. **Meshy credits: 0.**

## The image numbers (read this first)

`xeen_model_audit_20261130/compare_sheets.py` draws `sprites/<world>/<row>.mon`, the monster's *row* number, but a
row draws the image in its `imageNumber` (`../xeen_monster_images.json`). They differ for several rows of this part:

| Row | Image it draws | What the plan read instead |
| --- | --- | --- |
| D62 Witch (Coven A), D63 Coven Leader | **Darkside 63**: green skin, blue hair, purple robe, gold staff with a red jewel, gold jewellery | image 62, the Sewer Hag (D60: purple hair, brown robe, an orb). The plan's "purple hair, brown robe, orb glow" is the Sewer Hag, which has no row in our tables |
| D72 Sandro | Darkside 34 (the Power Lich's skull) | – |
| D94 Barkman | Darkside 19 (the Fire Blower's ash-grey stone with red cracks) | – |
| D89 Yog | Darkside 6 (the Darkside barbarian) | – |
| X86 Count Draco | Clouds 48 (the Gnome Vampire) | – |
| D80 Ct. Blackfang | Darkside 58 (the Vampire Lord) | – |
| D87 Sky Golem | Darkside 24 (the Onyx face) | – |

So the coven follows image 63, the picture Xeen draws for it, not the plan's colours (see DECIDE in the report).
`compare_sheets.py` should look the image up in `xeen_monster_images.json`; it was not changed here.

## What was built

| # | Rows (ids) | Body (installed) | Skins | Follows |
| --- | --- | --- | --- | --- |
| R7 | Coven A/B/C (11170–11172) | `xeen_witch.glb` + `xeen_witch_staff.glb` (both rebuilt from their installed sources) | `xcov_a` purple robe, sky-blue hair, green face and skin; `xcov_b` magenta-violet, teal hair, yellow-green; `xcov_c` (Coven Mother, darker) violet-black, navy hair, dark olive; staff: gold shaft, red glowing jewel (C darker gold) | Darkside image 63; B and C design. The Head Witch (11173) keeps `witch_d` |
| R8 | Sewer Stalker B, Stalker Matriarch C (11401, 11402) | `xeen_toad.glb` | `xstk_b` grass-green hide with yellow-brown ridges, `xstk_c` darker sewer green with brown ridges; both red eyes | Darkside image 4; C design. Wererat A and Rooka stay on `xeen_ratman` |
| R9 | Water, Cloud, Sky Golem (11591, 11592, 11594) | `xeen_m504.glb` (the earth elemental) | `xm504_water` deep blue to pale-blue foam, `xm504_cloud` soft white to cool grey (contrast 0.55), `xm504_sky` sky blue to white | Clouds 28 and 60; Sky design. Sand and Lava Golems stay on `xeen_m254` |
| R10 | Screamer, Demon C (11632) | `xeen_m438.glb` (Xeen copy of MM7's zombie), **not** `mm6_pmn2` | `xscr_a`: pale flesh (new skin channel, the short hair goes pale too so the head reads bald), blue trousers, the zombie's own wounds and bloody wrists and shins | Darkside image 67 |
| T1 | Crodo, Ellinger (11900, 11901) | new `xeen_m274.glb` (Xeen copy of `mm7_m274`) | `xmag_crodo` grey robe, slate cape, grey-white beard; `xmag_ellinger` navy robe and cape, white beard | Crodo has no portrait (M21's "thin and grey"); Ellinger's portrait `npc14954` |
| T1 | Sandro, Sandro risen (11283, 11926) | `xeen_lch.glb` | `xlch_sandro`: old brown bones, tarnished green-gold crown and plates, black mail, green bracers (his heart jar's green) | no portrait; image 34's brown skull. Distinct from the Power Lich's gunmetal and violet |
| T1 | Count Draco, Count Blackfang (11293, 11294) | `xeen_m422.glb` (they were on MM7's `mm7_m422` itself) | `xvam_draco` charcoal coat, deep wine cape, black hair; `xvam_blackfang` black coat, crimson cape, dark brown hair | images 48 and 58 (no portraits) |
| T1 | Barkman (11633) | `xeen_demon.glb` (MM6 demon, kept) | `xdem_bark` warm ash-grey body, ember-red harness | image 19 (Lord Xeen's `xdem_lx` is cold blue-grey with a blue harness) |
| T1 | Yog (11103) | new `xeen_bar1.glb` (Xeen copy of `mm6_bar1`) | `xbar_yog` grey-white fur top, loincloth and cuffs, dark leather gloves and boots (the body's red hair kept) | his portrait `npc14953` (a red-bearded man in furs; the body is MM6's female barbarian) |
| T2 | Great Hydra, Hydra C (11662) | new `xeen_hyd.glb` (Xeen copy of `mm6_hyd`) | `xhyd_c` purple necks and heads, four shades | Clouds 71. Hydra A/B stay on `mm6_hyd` |
| T2 | Gnome Vampire, Vampire A (11290) | `xeen_m422.glb` | `xvam_gnome` grey coat, charcoal cape, black hair; **scale 89.5** (0.75 of 119.3) | Clouds 48 |
| T2 | Mad Dwarf | – | **not done** | `xeen_dwa1` has no cloak geometry (tunic, trousers, beard, boots only); a green cloak needs a cape attachment or a new body. The tunic and trousers already match Clouds 7 |

The Druidess stays on `mm6_dru1` as the plan says.

### Bindings

Every binding copies an existing one of its new body (clips, events, sockets, strides) and changes model, skin, scale:
- Coven A/B/C: the Coven Head Witch's binding (witch clips and staff, scale 99, `scale_reference: Xeen Witch A`; the
  coven descriptors use the witches' sprites).
- Sewer stalkers B/C: Toad A's binding, scales 105 and 120 (Toad A 120). Drawn top 89 and 102 on a descriptor height of
  160; Xeen caps radius at 60, so the wide toad keeps its collision radius as the toads do.
- Golems B/C/E: Earth Elemental A's binding (its `Walking` clip; the golems played `Walk2`, which `xeen_m504` also has;
  Attack, Hit, Death, Dead, Fidget, Standing all exist), scales 120/130/135 (drawn 240/260/270; the golems on
  `xeen_m254` drew 259).
- Screamer: Zombie A's binding without its forearm club, scale 110 (drawn 193, descriptor 179). Clips Standing, Walk2,
  Attack, Hit, Death, Dead, Fidget all exist on `xeen_m438`.
- T1/T2: each row's own binding with model and skin changed; the Gnome Vampire's scale 119.3 to 89.5.

`monsters.yml`: the coven and vampire families moved from `stand_in` to `sprites` (same borrowed descriptor, so
`monster_descriptors.txt` did not change), with `model` and each tier's `skin`; the moved tiers and bosses carry
`model:` where it differs from the family's. Characters (Crodo, Ellinger, Sandro risen) carry no skin field.

## Scripts (this folder)

| Script | What |
| --- | --- |
| `show_bindings.py` | prints resolved bindings (`--full` for the whole entry) |
| `make_entries.py` | builds binding entries from a recipe (`copy_from`, `set`, `drop`) |
| `bind_entries.py` | targeted `actors.yml` edit: replaces only the named entries' text blocks; an entry using an anchor of a replaced block is re-written expanded (same content); reloads and compares |
| `edit_text.py` | exact counted replacements (for `monsters.yml`) |
| `locked_apply.sh` | the brief's lock step: `bind_entries.py`, `edit_text.py` + `build_world.py`, `--headless-validate-actor-models` under `flock output/xeen_locks/bindings.lock` |
| `staff_skin.py` | new skins on the witch staff (recoloured base texture, own emission colour) |
| `glbinfo.py`, `bounds.py` | GLB variants/clips/materials; bind-pose mesh bounds for `add_region.py` boxes |
| `tour_sheet.py` | contact sheet of a tour's captures |
| `before_after.py` | the before/after sheets (original sprite or portrait, old capture, new capture) |

Specs (git-ignored JSON, kept here): `spec_coven.json`, `body_coven_hair.json` (ch 1), `body_coven_mask.json` (ch 2),
`body_coven_skin.json` (ch 3), `spec_coven_staff.json`, `spec_sewer_stalkers_toad.json`, `body_stalker_eyes.json`
(ch 1), `spec_elem_golems.json`, `spec_screamer.json`, `body_screamer_skin.json` (ch 1), `spec_characters_m274.json`,
`spec_characters_lich.json`, `spec_characters_vampires.json`, `spec_characters_demon.json`,
`spec_characters_bar1.json`, `spec_hydra_great.json` (per material group: HydraB and HeadsC carry three ramps).

Rebuild (each from its installed source in `assets_source/worlds/<w>/models/`):

```
T=level_generation/creatures/xeen_tiers_claude; R=$T/remake_b
python3 $T/xeen_tiers.py <xeen>/xeen_witch.glb w1.glb $R/spec_coven.json
python3 $T/add_region.py w1.glb w2.glb $R/body_coven_hair.json        # then body_coven_mask.json, body_coven_skin.json
python3 $R/staff_skin.py <xeen>/xeen_witch_staff.glb export/xeen_witch_staff.glb $R/spec_coven_staff.json
python3 $T/xeen_tiers.py <xeen>/xeen_toad.glb t1.glb $R/spec_sewer_stalkers_toad.json
python3 $T/add_region.py t1.glb export/xeen_toad.glb $R/body_stalker_eyes.json
python3 $T/xeen_tiers.py <xeen>/xeen_m504.glb export/xeen_m504.glb $R/spec_elem_golems.json
python3 $T/xeen_tiers.py <xeen>/xeen_m438.glb z1.glb $R/spec_screamer.json
python3 $T/add_region.py z1.glb export/xeen_m438.glb $R/body_screamer_skin.json
python3 $T/xeen_tiers.py <mm7>/mm7_m274.glb export/xeen_m274.glb $R/spec_characters_m274.json   # likewise lich,
#   vampires, demon (xeen sources), bar1 and hyd (mm6 sources)
check_winding.py (0 inverted on all ten); tools/install_model.py export/<name>.glb --world xeen
```

## Checks (2026-12-01)

- Winding: 0 inverted closed parts on all ten exports.
- Actor models: 342 descriptors on 89 models, 0 refused, after every step.
- `check_actor_heights.py`: 128 ranged model rows, 0 launching above the drawn body (rc 0).
- `floor_audit.py --world xeen` on every changed descriptor: 0 floor problems (worst walk dips: Yog -2.2, golems
  -1.6, coven -1.3; Barkman's and the Great Hydra's feet +0.6 and +1.9 above, inside the tolerance and unchanged bodies).
- `build_world.py --check`: 0 differ after each `monsters.yml` change.
- In game: XD-21 tours (sheets `ingame_fam1.jpg`, `ingame_fam2.jpg` here; frozen left, live right): coven, stalkers beside Toad A and the Wererat,
  the golems beside the Sand Golem, the Screamer beside Zombie A, Crodo, Ellinger, both Sandros, the vampires (Gnome,
  B, Draco, Blackfang), Barkman and Lord Xeen, Yog beside Barbarian C, the hydras.
- Bestiary recaptured for all 19 ids; before/after sheets `before_after_*.jpg` here.

## Open points

- **Coven colours:** image 63 followed instead of the plan's Sewer Hag colours (above). Switching to the plan's
  colours is a spec change and a rebuild (`spec_coven.json` and the three `body_coven_*.json`).
- **Mad Dwarf green cloak:** not possible on `xeen_dwa1` (no cloak geometry).
- **Gnome Vampire collision:** only the model is scaled. A placed actor stores its own height and radius in the map's
  scene (20 in `xeen_dd03`, `xeen_xd24`), and the engine draws the model at `actor height / descriptor height`, so
  changing the descriptor alone would draw the placed ones at full size again. The descriptor's height 132 and radius
  51 (0.75 of 176/68) should change together with those placed actors (A2 and the map lanes).
- **Screamer body:** the plan named `mm6_pmn2`, a robed, bearded, long-haired caster with boots; the MM7 zombie is
  shirtless, barefoot and bloodied like image 67. The zombie's headband shares the trousers' region, so it is blue.
  No screaming mouth on either body.
- **Yog:** his portrait is a red-bearded man; the body is MM6's female barbarian (as all Xeen barbarians here). Only
  the skin was in scope.
- **Sewer stalker collision height:** descriptor 160 against a drawn top of 89/102 (the toads have the same 160 against
  102). Not an error for `check_actor_heights.py` (no ranged attack).
- `tools/xeen_site/capture_monsters.py`: fixed a crash on the new overlay scene `xeen_x1_dimensional_travel.scene.yml`
  (no `initial_state`); it now skips such scenes.
