# Command talent icons (the Summoner's solo path), 2026-12-11

Status: **installed** (`assets_dev/engine/icons_x2/talent_<id>.png`, `talents.yml`); awaiting the user's review.

Icons of their own for the nine talents of the Command tree (`assets_dev/engine/data_tables/talents.yml`, design
`devdocs/hotn/CLASSES.md` "Solo: the Command path"), replacing the stand-ins borrowed from the earlier sets (Weapon
Training, Marksman, Battle Frenzy, Overload, Quickfoot, Attunement, Shield Wall, Pinning Shot, Resolve). Made the way
the approved solo talent icons were ([solo_talent_icons_20261114](../solo_talent_icons_20261114/README.md)); its
scripts were copied here and adapted. Viewer: [viewer.html](viewer.html) (self-contained; the nine at 40 and 128 px
with their effects, and a 40 px row beside every installed talent icon), published as the Artifact
https://claude.ai/artifact/9wqmU8E2nGR9TbSgxodw61.

## Where they are drawn

The solo action bar (`game/ui/GameplaySoloHud.cpp`) and the Talents page (`game/ui/GameplaySoloTalentsPage.cpp`), as
in the earlier set: `icon_item` through `GameplayUiRuntime::ensureItemIconTextureLoaded` from the `engine x2` icon
package, with the item-icon decode (near-magenta and near-cyan texels keyed out, `ImageAssetLoader.cpp` >= 248 /
<= 8). The teal glow does reach pure cyan: the export nudged 1 to 75 texels per icon (Swift Return the most).

## Style and subjects

- Style inputs: [refs_spell_icons.png](refs_spell_icons.png) (the earlier set's twelve spellbook icons) and
  [refs_talent_icons.png](refs_talent_icons.png) (twelve approved talent icons, `scripts/make_talent_refs.py`), so the
  new row matches the finish and fill of the rows it sits beside.
- [CODEX_BRIEF.md](CODEX_BRIEF.md). **Command colour identity: burnt amber and dark burnished bronze, with a teal
  spirit-bond light as the tree's mark in every icon** (Arms is steel and blood red, Archery wood and leaf green,
  Arcana violet and blue, Any gold and bone).
- [icons.json](icons.json), written by `scripts/make_icons_json.py` (subjects and palette live there).

| Talent | Subject |
| --- | --- |
| Pack Leader | snarling wolf head and grinning horned imp head under one bronze collar ring, a teal leash chain |
| Mark Prey | teal crosshair mark over a lit grey-green brute running right, three amber claw slashes |
| Feeding Frenzy | wolf jaws from the front inside an almost full amber meter ring, a teal spark |
| Bloodied Pact | teal spirit orb bursting into shards, a red pact sigil re-forming at its centre |
| Swift Return | spirit wolf leaping out of an amber summoning circle, a teal return arrow arcing back |
| Kinship | open hand and clawed beast paw joined by a teal spirit thread |
| Iron Hide | round shield of beast pelt over iron and stone plates, arrows snapping against it |
| Twin Bond | two amber summoning discs on a diagonal (wolf, imp), linked by a teal chain |
| Last Stand | teal spirit wolf leaping over a fallen bronze shield, taking a sword blow in sparks |

## How they were made

- `scripts/run_batch.sh`: three parallel `codex exec` workers, each in a shared slot
  (`level_generation/creatures/claude_shared/codex_slot.sh`; built-in image generation, `-i` both reference sheets,
  `-C` repo, `-s workspace-write`, `--add-dir ~/.codex/generated_images`), positions 1-3, 4-6 and 7-9. Records as
  before: `masters/<id>.png` (512 x 512 RGBA), `raw/<id>_<n>.png`, `raw/runs_<id>.json`, `raw/batch_<tag>_*`.
- The workers' own checks passed all nine first candidates. One review pass (batch d, `run_batch.sh d "2, 8"
  "<correction>"`) redid two, judged at 40 px beside the installed set:
  - Mark Prey: the brute was dark brown and turned into a muddy blob under the crosshair (`raw/mark_prey_1.png`,
    master kept as `raw/mark_prey_master_round1.png`); the redo is a lit, larger figure.
  - Twin Bond: a wide strip of two edge-on circles that shrank to two smudges (`raw/twin_bond_1.png`, master
    `raw/twin_bond_master_round1.png`); the redo puts two near-full discs on a diagonal and fills the square.
  `scripts/mark_review_records.py` marked those first candidates not selected (the worker had left both selected).
- `scripts/build_previews.py`: `runtime_x2/talent_<id>.png` (128 x 128 RGBA, subject fitted to 124 px, 0644),
  `previews/contact_40px.png`, `previews/contact_128px.png`, `previews/beside_talents_40px_x2.png` (every installed
  talent icon by tree, then Command, at 40 px, magnified 2x) and viewer.html. `scripts/check_viewer.sh` renders the
  viewer in headless Chrome at 1280 and 390 px.
- Spend: no paid API calls. Codex subscription only: 11 image generations for 9 icons, about 156,000 Codex tokens
  (batches a 44,929, b 40,755, c 29,548, d 40,862).

Review notes: every icon reads at 40 px and the row reads as its own tree (amber discs and teal light) beside the red,
green, violet and gold rows. Pack Leader and Iron Hide are the busiest at 40 px; their outlines (two heads, a round
shield) still carry. Twin Bond and Feeding Frenzy share a round amber ring, told apart by the pair of discs.

## Install

- `scripts/install_icons.py`: `runtime_x2/talent_<id>.png` to `assets_dev/engine/icons_x2/` and, as the source copy,
  `assets_source/engine/icons_x2/` (0644, temp file and rename: `assets_dev` files share inodes with output mirrors).
- `scripts/set_talent_icons.py`: the nine entries' `icon_item` became `talent_<id>` and the "Icons are stand-ins"
  note went (temp file and rename). Not cooked, as before.
- Checked in a game run: `scripts/capture_talents.sh` (the phase-4 save and binary of `build/tmp_summoner_command/`,
  `scripts/tour_talents_command.yml`) wrote [captures/talents_command_tab.png](captures/talents_command_tab.png): all
  nine load on the Command tab, no keyed-out holes.

## Rerun

```
python3 level_generation/ui/command_talent_icons_20261211/scripts/make_icons_json.py   # after talents.yml changes
level_generation/ui/command_talent_icons_20261211/scripts/run_batch.sh                  # skips existing masters
python3 level_generation/ui/command_talent_icons_20261211/scripts/build_previews.py
python3 level_generation/ui/command_talent_icons_20261211/scripts/install_icons.py
```

To redo one icon, move its master to `raw/` and run `run_batch.sh <tag> "<position>" "<correction>"`.
