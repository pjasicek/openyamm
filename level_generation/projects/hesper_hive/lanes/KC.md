# Lane KC: creature colours (variety across tiers and families)

Started 2026-11-25. User after playing Kreegfall: "would be nice to bring some more colors I guess for the
'variants'? even to the kreegans? like we have 99% red it looks like."

## State

Phase 2 done (H-77): the bolder palette, the HSD mask renormalisation and the Pit Lord armour variants are installed
in `output/hesper_hive/root` (sources in `assets_source/worlds/hesper/models`, pre-KC copies in
`output/hesper_hive/KC/backup_source/`). Judged in game: `output/hesper_hive/KC/ingame_after.jpg` (Kreegfall's
Ashgate square and D04's Brood Nest, one row per family). `tests/slice_route.yml` passes (180 steps,
`output/hesper_hive/KC/runs/`). Phase 1 proposal kept below for the record.

## Tools (lane KC)

- `tools/kc_apply.py` (phase 2, the source of truth for the bound skins' ramps and glows): `build` reads each creature
  project's export, renormalises the HSD mask (refitting the unbound variants to their old look, mean error 3-9
  8-bit levels, `KC/install/report.json`), writes the SKINS ramps (key colours on the reference skin's luminance x
  gain) and glows, adds pl_a/pl_b/pl_c with a plate mask to the seven Pit Lord armour GLBs; `install` runs
  `tools/install_model.py --world hesper --root output/hesper_hive/root`. Each project README now says to re-run it
  after a re-export.
- `tools/kc_capture.py outside|inside|sheet`: screenshot tour that parks the native actors and summons every tier
  of a family in a line (immobile, not hostile) at fighting distance; `sheet` builds `KC/ingame_after.jpg`.

- `tools/kc_pose.py`: bakes each actors.yml row into a static GLB posed at its standing clip's first frame (body +
  socket attachments, skin variant resolved), recolouring every ramped material exactly like `fs_model.sc`
  (luminance -> range -> 16-stop ramp, mixed by the mask channel). Reads `output/hesper_hive/assets_source` (same
  GLBs as the root, PNG images; the root's are cooked .oytex). `--proposal` overrides ramps/emission per skin
  material; `mask_normalise` previews a mask rebuild. Honours `openyamm_specular` (matte skins), else Blender mirrors
  the red sky onto every skin.
- `tools/kc_render.py` (Blender, `slot.sh 16`): one tile per actor, Kreegfall-like light (dim red sky ambient, warm
  low key, orange lava bounce, faint rim), dark basalt floor.
- `tools/kc_sheet.py`: family rows, optional before/after.
- `tools/kc_palette.py`: key-colour ramps (hue/chroma from keys, per-stop luminance from the accepted ramp x gain,
  so the paint's value structure is kept) and `maskdebug` (each channel in a signal colour).

## Findings (survey)

- In game the Kreegan "castes" are three models with one skin each (Drudge `hsd_a`, Trooper `hkr_a`, Overseer
  `ov_a`); their B/C variants are unused. Every family's A tier and most B/C tiers are red flesh; tiers differ mainly
  in value. The red sky ambient of Kreegfall pushes everything further to red.
- Masks: Overseer, Bloat, Maw, Gloamer, Ashkite, machines have hard masks (full recolour). The HSD body (Drudge,
  Trooper, Pit Lords, Tyrant, Harvester) has soft weights summing to ~0.76 on the skin, so a ramp only tints it:
  needs a mask renormalisation (R+G+B to one on skin texels; no new art, A ramp refit). Hound R+G and Pyre-Gog,
  Cinderling R/B/A sum to ~1: recolour every skin channel together. Brood sums ~0.86 (acceptable).
- Not ramp-recolourable: Trooper armour plates (`HKR_Plate_*`), Pit Lord / Tyrant / Harvester armour and weapon
  attachments, hound back plates and collars, egg clusters, spawn pods, ganglion, Grafted Custodian (no masks).
- The red vein network on the HSD bodies is outside every mask (painted fissures): it stays as the ember seams.

## Done

- `output/hesper_hive/KC/lineup_current.jpg`: current line-up, all 49 actors, Kreegfall light.
- `output/hesper_hive/KC/palette_before_after.jpg`: before/after, same light and camera (tiles in `KC/tiles/`).

## Proposal: one line per family

- Kreegan castes: Drudge stays oxblood (the classic red Kreegan), Trooper ash-charcoal with its ember seams, Overseer
  plum-violet with tarnished-gold plates and gold glow, Vharg ash-grey with black iron and rust leather: three castes
  read apart by hue at range. Needs the HSD mask renormalised (Drudge/Trooper).
- Pit Lords: A bronze-black skin with black-iron armour, B rust-iron with bronze armour, C obsidian-violet with
  tarnished gold armour and white-gold glow; the armour carries most of the change, so it needs its own mask.
  Tyrant bone-white skin under the bone armour; Sin-Harvester gilded.
- Hounds: Ash Hound ash-dun, Hellhound soot-black with orange ember, Hellmaw rust with yellow-hot ember, Cerberus
  black-violet, Three-Jaws tar-black with gold ember; Ashjaw keeps its pale ash.
- Cinderlings: vermilion imp, soot imp with rust wings, pale ash imp; Crucible Mother kept (black and molten gold).
- Pyre-Gogs: sulphur-orange flesh on charred plates, brimstone on bronze, ash on obsidian-violet; High Pyre gilded
  plates. Sets them apart from the red Kreegan at a glance.
- Brood: amber/umber, bruise on obsidian, olive on tar, bone on olive; Mother bruise with bone carapace. Glow colours
  stay per H-61 (A ember, B yellow-hot, C/D/Mother sickly yellow-green).
- Bile Bloats: A liver-red and C khaki kept, B bruise-purple on tar, the Swollen corpse-pale with bruise plates.
- Gullet Maw: rose-flesh on tar chitin (a flesh-pink signature for the dungeon boss).
- Crawlers: bruise-violet, brimstone with rust joints, tar-black; acid glow kept.
- Gloamers: umber, tar, corpse-pale Brood-Host; green pores kept.
- Ashkites: ash-grey, soot with oxblood wings, bone with plum wings (its violet glow kept).
- Machines and Custodian: unchanged; the cold blue stays Ancient tech.

## Limits found (mask or material work in phase 2)

- HSD body mask (Drudge, Trooper, Pit Lords, Tyrant, Harvester): soft weights, R+G+B ~0.76 on skin. Proposal uses a
  renormalised mask (`mask_normalise` 0.1-0.4); phase 2 writes it as the new mask and refits every tier's ramps.
- Pit Lord armour (pl_pauldron/bracer/greave) has no mask or variants: shown with a whole-material ramp preview; phase
  2 adds variant materials with a mask on those textures. Same for Trooper plates (kept rust-red; fine on charcoal).
- Pyre-Gog flesh R weights are soft (median 0.4): sulphur reads orange-brown rather than bright; a renormalised mask
  would push it further.
- No masks at all: egg clusters, spawn pods, ganglion, Grafted Custodian, brood egg sac, hound back plates and
  collars. Left as they are.

## Final palette (installed)

| Family | A | B | C | Uniques / bosses |
| --- | --- | --- | --- | --- |
| Kreegan castes | Drudge oxblood, ember | Trooper charcoal, yellow-hot | Overseer plum + gilded plates, white-gold | Vharg ash-grey, black iron, violet glow |
| Pit Lords | bronze skin, bronze armour, ember | bronze-black, chitin armour, yellow-hot | pale bronze, gold armour, white-gold | Tyrant bone-white, violet; Harvester gilded, violet |
| Hounds | rust, ember | soot-black, yellow-hot | pale tan (Hellmaw), white-gold | Cerberus soot + chitin, white-gold; Three-Jaws tar-black, violet; Ashjaw kept |
| Cinderlings | vermilion, ember | soot, yellow-hot | bone-ash, white-gold | Crucible Mother kept (black, molten gold) |
| Pyre-Gogs | sulphur flesh, amber plates, ember | dark sulphur, soot plates, yellow-hot | pale brimstone, ash plates, white-gold | High Pyre gold plates, violet |
| Brood | bruise-violet, ember | violet-black, yellow-hot | pale mauve, bile | D bone + violet, bile; Mother violet + bone carapace, bile |
| Bile Bloats | kept (hive red) | dark maroon | kept (khaki) | the Swollen corpse-pale, violet |
| Crawlers | tar | dark tar | bone-ash | acid kept (bile) |
| Gloamers | umber, ember pores | dark umber, yellow-hot pores | corpse-pale, bile pores (brood host) | - |
| Ashkites | ash-grey | soot, rust wings | bone, gold wings, white-gold (cast glow too) | - |
| Kept red / unchanged | Gullet Maw, ganglion, pods, eggs, machines, Custodian | | | |

Chitin keys are near-black purple, horns stay bone (unmasked). Glows: ember #ff6a1a, yellow-hot #ffc23a,
white-gold #fff0c0, violet #a060ff (uniques/bosses only), bile #9eb550 (H-61).

## Still reading close (in game)

- Pit Lord C and the Sin-Harvester are both gilded; the Harvester's mantle and violet glow separate them up close
  only.
- Crawler A and B (tar, dark tar) and hound A and Ashjaw at range; Cerberus and Three-Jaws differ mainly by glow.
- Brood A-C are small next to D and the Mother; their value step shows indoors, less outdoors.
- Bile Bloat A and B (both hive red, B darker): kept red by H-77.

## Notes

- `hh_brood.glb` was built from the project's newest export (15:56, carrying K7b's uninstalled H-61 fix: weaker bile
  on C/D/Mother); its egg sac attachment was not reinstalled.
- `hh_ashkite_claude/binding.yml`: Ashkite C cast glow white-gold (was violet); world tables rebuilt with `build.py`.
- Hound plates/collars skipped (H-77): captures show no two hound tiers confused by them.

## Next

- Orchestrator's call on the close pairs above.

## Requests

None yet.
