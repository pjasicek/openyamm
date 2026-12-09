# Lane P: models (props, vegetation, structures)

Paths are from the repository root; `kore/` is `level_generation/projects/web_world2/kore/`, `hesper_hive/` is
`level_generation/projects/hesper_hive/`. The rules of `kore/PLAN.md` section 5 bind you and are not repeated here.
The work list, with every name, size, source, wave and credit, is the companion file
[P_INVENTORY.md](P_INVENTORY.md).

## 1. Mission

You make every Kore model that is not a creature: the structures that are built geometry, trees and hedges, up to
fifty Meshy props, the deck miniatures and the items that lie on the ground. Each is promised to the map lanes by
name and size on the first day of its wave and replaces their stand-in under that name. A model is done when it is
measured, installed, bound and shown beside its painting in a picture from the game.

## 2. Read first

1. `AGENTS.md` and `CLAUDE.md`; `kore/PLAN.md` sections 5, 7, 8 and 10.
2. `kore/lanes/P_INVENTORY.md`.
3. The baseline: `kore/baseline/world/outdoor.md` ("How a deck is closed", "Landmarks: what each is made of", "The
   look down", "Vegetation", "Performance budget") and `outdoor.yml`; `breakables.md` (K-12, K-25) and
   `breakables.yml`; `environment.yml` (`wells`, `interactables`); `SLICE_0.md`; `ENGINE_WORK.md` W-3 and W-9;
   `kore/baseline/systems/cradles.md` sections 3, 5, 7 and 9; `items.yml`; `kore/art/STYLE.md` and the paintings
   `kore/art/raw/p01_cradle.png` to `p06_loot.png`.
4. The repository's guides: `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md`;
   `level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md` section 0;
   `devdocs/agents/ASSET_GENERATION.md` "Installing 3D models"; `devdocs/WORLD_DECORATION_CONTRIBUTIONS.md`;
   `devdocs/ANIMATED_DECORATIONS.md`; `devdocs/GROUND_ITEMS_3D_BEHAVIOUR.md` section 2;
   `level_generation/props/items_claude/GROUND_ITEM_3D_PLAYBOOK.md`; `openyamm-studio/README.md` "A Blender model".
5. Hesper, which did each job first: props `level_generation/props/hh_kit_claude/README.md` and `hesper_hive/lanes/`
   `M.md`, `K6.md`, `V-P.md`; structures `lanes/K8.md` and `level_generation/props/hh_landmarks_claude/README.md`;
   items `lanes/GI.md`; trees `level_generation/decorations/mm8_3d/trees_other/README.md`.

## 3. What you own, and what you never touch

Four project folders, each made by copying a finished project's scripts and renaming `hh_`, `hesper` and the ledger
path. None exists yet. All are `level_generation/props/kr_*`, where lane W's build looks for `binding.yml`.

| Folder | Copy from | It makes |
| --- | --- | --- |
| `level_generation/props/kr_structures_claude/` | `props/hh_landmarks_claude/` (`lib/lm.py`, `tools/`, `testfield/`) | routes S and B of the inventory; your test field |
| `level_generation/props/kr_kit_claude/` | `props/hh_kit3_claude/scripts/`, and `hh_kit2_claude/scripts/finish_chest.sh` with its `build_chest.py` for the canister | Meshy props; `props.json` (the registry); `binding.yml` |
| `level_generation/props/kr_trees_claude/` | `decorations/mm8_3d/trees_other/` and `trees_broadleaf/scripts/make_willow.py`, `undergate.py` | trees, the Cradle's small trees |
| `level_generation/props/kr_items_claude/` | `props/items_hesper_hh_claude/` | items on the ground |

Also yours: `kore/tools/mini_deck.py` (to write, `ENGINE_WORK.md` W-3); the hook `kore/maps/<key>/landmarks_p.py`
in a map's project (you write it, lanes O and D call it); the sources your installs write
(`assets_source/worlds/kore/models/kr_*.glb` that are not creatures, `assets_source/worlds/kore/world_items/`);
logs, your stage and captures in `output/kore/P/`, review sheets in `output/kore/review/P/`;
`kore/lanes/P_STATE.md`; your rows in `kore/SPENDING.md`.

Never touch: the package's tables and manifests (lane W's `build.py` writes them from your `binding.yml`);
anything else in a map project; `kore/baseline/` (ask the file's owner); the projects you copy from and
`claude_shared/` (copy, never edit); engine models and `assets_dev/engine/models/*.yml`; lane C's bodies, which
include the four prop-actors of `monsters.yml` (decanting bank, sensor post, hung hive, hung seed pod); lane T's
textures.

## 4. What you get from other lanes, and what they wait for from you

| From | What | Until it lands |
| --- | --- | --- |
| T | Face textures for structures, by name: the seven tile sets, and hull panel, rib, hedge leaf (alpha-cut top), pane (graded alpha), wax, ceramic, brass. The blossom leaf atlas; the Fall's sky panel and snow column. The fault tag's plate (`kore/art/ui/fault_tag/`). The 47 item icon masters (the plume and bullhorn by the end of wave 4). The paint-over tool `kr_paintover.py`: you run it on your own capture, and the result is a target once T accepts it | Placeholders of the same names, asked of T on a wave's first day; the pipeline's own leaf atlas; concept crops as masters |
| W | Row numbers and final names (`kore/world/NAMES.md` wins over the inventory's proposals); `build.py`, which merges `binding.yml` (Hesper's format: `hesper_hive/lanes/W.md` "Binding fragments") and your item bindings; a map id for the test field | Your own renders |
| O | In `kore/maps/<key>/built.json`: each landmark shell's id (`thing:lm_<name>`), cell, footprint and door. Each deck's `heights.json`, built `sketch.yml` and ground preview for the miniature. The results of P9, P11 and the far-crown check | `outdoor.yml` |
| C | The Tiller's mesh (C-28 of `C_WORKLIST.md`), for the hulks; the Hung Hive's mesh (C-03), for D05's hive decorations | True-size boxes |
| E | The game and `oymap` in `output/kore/bin/`. `tools/install_model.py` cooks with `build/game/openyamm_model_texture_cook` and takes no other: ask E for a cooker option | The test field waits; installs wait |

| Who waits | For what |
| --- | --- |
| O, D | Every name of the inventory: its row and size on the wave's first day, the finished model before the wave's gate. Lane O starts `kr_p1.odm` only after slice 0's pieces |
| W | `binding.yml`; the item block; every state row's name, because a state's model loads only if its name is a literal in a `SetSprite` call (`cradles.md` 7); any model a missile, strike or burst effect needs (`PLAN.md` 10, item 4), on request |
| C | The fault tag, which its prop-actors carry |

## 5. Work, wave by wave

**Names and sizes first, in every wave.** On the wave's first day put each of its names into `binding.yml` with its
row (hint, radius, height, light) and a box GLB of the true size (origin bottom centre, front glTF +Z), so lane W
can number it and no binding names a missing file. Until then lanes O and D build their own stand-ins
(`O_INVENTORY.md` section D, lane D's `STANDINS`) and swap by name; an item's stand-in is its icon bound to the
engine ground model of its `like` item. A finished decoration replaces its box without a map rebuild. A structure
fits lane O's shell: your hook (`apply(things, gen)`, as `hesper_hive/maps/kreegfall/landmarks_k8.py`) swaps the
shell for your GLB by id. That swap makes the map lane rebuild and rebake the map (rule 11), so finished
structures are handed over in one batch before its bake, announced in Requests.

| Wave | Tasks (inventory sections) | Done when |
| --- | --- | --- |
| 0 | Create the four projects and the test field; claim the two Meshy workspaces. First, slice 0's pieces: `kr_hull_wall` and its rib, `kr_terrace_rail`, `kr_hedge_wall`, `kr_tree_cypress`, `kr_tree_broadleaf` at 3,000 triangles (plan 10.13), the `kr_fault_tag` rows, `kr_fall_panel` with the snow column for proof P11 (plan 10.11), a full-size box of `kr_first_tree_crown` for the far-crown check (1, 2, 4). `mini_deck.py` and `kr_mini_standin` from `hesper_hive/maps/kreegfall/heights.json` (5). The Cradle's fifteen rows in a first version, for lane W's test map `w0`. Species files and first sheets for blossom, willow and poplar | `kr_p1.odm`, `kr_p0.blv` and `w0` build with your pieces and their proofs run. A failed proof changes your list: P9, a hedge 1,024 long, then fewer triangles a tree; P11, no sky panel; the far-crown check, the crown as a walk-through structure; P1 to P3, the miniature rows they name are dropped, so Lastleaf's mesh waits for G0 |
| 1 | Everything marked 1: the Rind's set pieces and ice; the terrace, two halts, the rail, three glasshouses with panes, the Fall; the Cradle finished; canister, beacon lamp, dew basin; D01, D02 and D04's props; `kr_tree_sapling`; the Firstleaf miniature from `outdoor.yml` and lane O's whole-deck land; all 47 icons bound, wave 1's own item models | G1's route shows no box, no stand-in of lanes O and D for a thing of yours, and no item placeholder |
| 2 | The First Tree, the spires, the aqueduct, the Lock wall and gate, the Aviary's dome, the Parterre's hedges, five halts; blossom, willow; D03, D05 and D06's props; the taps; the miniature again from the built deck; wave 2's items. When W-9 lands, check with lane O that each breakable structure breaks as a model of its own | G2 |
| 3 | Lastleaf's structures (the Combine, silos, the tower, stern doors, the Midden, the Byre's yard, logs, fuel cells, hatches, hulks); poplar, bare tree, autumn willow and orchard tree, giant cap; D08, D09, D10 and D12's props; windfall; Lastleaf's miniature; wave 3's items | G3 |
| 4 | D13 and D14's props; the four miniature rows at 1:10 and 1:16; wave 4's items. Last, D07 and D11's props and their two relic models (`PLAN.md` section 8) | G4; D07 and D11's rows are installed and bound |
| 5 | What D07 and D11 ask for as they are built; fixes from the balance and frame-rate passes | G5: no box and no stand-in left |

## 6. How

| Route | How it is made | How it is measured | How it is installed |
| --- | --- | --- | --- |
| S, outdoor structures | One Blender script a structure on `lib/lm.py`: map units, Z up, the door facing -Y, a foundation skirt, convex flat faces, UVs at one texel a unit, materials named after lane T's textures. Shape by the test field's loop, below | Faces after the importer's joining within the inventory's budget. Studio refuses a face under 32 square units, a corner under 2 degrees, a concave face and a mesh over 1,000 faces | Not installed. The GLB stays in `kr_structures_claude/out/`; the hook's registry (id, GLB, title, door mesh, `raise`) gives it to `gen.py` as `kind: model`, `from: {glb: ...}`. A breakable is a GLB of its own |
| B, set pieces | Blender scripts; ice and glass with `openyamm_translucency`, glow by an emissive map and `openyamm_pulse`, moving snow by `openyamm_uv_scroll`; solid ones get a proxy from `scripts/collision.py` | Guidelines section 9; winding | As M |
| M, Meshy props | `kit.py master` and `kit.py codex` (five HD views from a concept crop), Smart Topology (5 credits), `prep_uv.py` (`uv_atlas.py`), the layout gate, a 4K paint on the locked UVs (10), `finish.sh` (4K to 2K once, gentle grade, `gutter_fill.py` last, LODs at 0.5, 0.25 and 0.12; none under 3,000 triangles, where Hesper's pickups changed shape on approach) | Before paint: atlas at least 65 %, stretch p90 at most 1.5, spread at most 1.3, fragments at most 3 %. After: `check_winding.py` 0, the size of the inventory, the review strip | `tools/install_model.py --world kore`; then its row in `binding.yml` (`scripts/binding.py`: hint, radius, height, light, collision; lid and lever parts with their clips by hand) |
| T, trees | A species file and `./build.sh <id>`. The pipeline traces a crown from a sprite and Kore has none: Codex paints a flat silhouette card a species, entered where `common.py` reads sprite and height (`inventory.json`); a metre is 81.7 units | Nearest level at most 3,000 triangles, four levels, `lod_check.py`, `undergate.py` | `tools/install_model.py --world kore` (the copied `common.py` says `--engine`: change it) |
| I, items | Lane GI's route: `designs.py` from `items.yml`, the icon's master, Smart Topology (5), Codex-painted views, the PBR bake | Winding; `tools/item_model_shapes.py --bindings <Kore's items.yml> --check`; in lane W's scenario, hover names the item and a click picks it up | `tools/install_model.py --world-items --world kore`; the binding block goes to lane W |
| Miniature | `mini_deck.py`: the walkable square as two-cell quads, the walls, blocks for landmarks, a cone for every four trees, one top-down picture that is also the emissive map of the Rind's copy | Under 15,000 triangles; no collision | As M, one row a scale |

**The test field** (`PLAN.md` 10, item 14) is a small outdoor map of your own in `kr_structures_claude/testfield/`,
as K8's `hh_landmarks_claude/testfield/` and `tools/kreegfall_k8.sh`: built and baked with `output/kore/bin/oymap`
into a stage under `output/kore/P/` (hard links of `assets_dev`) and run (rule 5) with `--binary
output/kore/bin/openyamm --assets <stage>`, never installed in the package. The loop: box, build, bake, a tour
capture from the painting's camera, a paint-over that keeps the geometry, build to it, the sheet. A decoration
model is checked there too before a map lane sees it.

```sh
tools/heavy.sh 16 /snap/bin/blender -b --factory-startup --python <script> -- <args>
python3 tools/creature_workspace.py claim --project level_generation/props/kr_kit_claude/meshy \
    --identity kore:kr-kit --owner "<session>" --budget 1150      # kr_items_claude/meshy: kore:kr-items, 250
scripts/meshy_job.sh <job> image-to-3d|retexture <credits> "<what>"    # logs the row, submits, polls, downloads
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py <export.glb>
python3 tools/install_model.py <export.glb> --world kore
```

What Hesper learned, where it applies here:

- K8: long thin quads become slivers the importer refuses; cut them across into strips (`Part.face`).
- K8: scatter dropped a rib arch between the camera and a dungeon's mouth; give every door an apron mesh.
- M: thin rings and lattices pack under 65 %: cut arcs open or lower `partuv_threshold`; never paint a failed
  layout, never rerun the UV step after an upload (the packers differ run to run).
- K6: Meshy's paint drifts from the palette and ivory machines come back rusty, the rust marked as metal: regrade
  the region in `maps.py`, do not repaint. Judge glow in a game-like render, a dark base under its emissive map.
- V-P: one Blender job a prop held every heavy slot; batch the stages (`batch_run.sh prep|finish`).
- V-P: a master showed a dais the map did not want; check each master against the inventory before paying.
- Kit, 2026-12-02: a collision shell walled a monster into a cave under a prop: fill roofed space no walker
  reaches; record a hand-made proxy in `props.json` so a rerun keeps it.
- H-114, behind rule 15: only beacon lamps, signal lamps and wells carry a light; the fault tag (339 placed) is an
  emissive pulse. Tell lane O when a lit row's light changes: its baked lamps are renewed.
- GI: the user met the magenta placeholder on a dungeon floor; that is why every icon is bound in wave 1.
- MM8 trees: the user saw black crown hearts; `undergate.py` is the check.

## 7. Checks before you say done

- Size, origin and facing match the inventory; a structure's door stands where lane O's shell has it.
- The route's measures (winding included) are met and written in `props.json` or the species' `work/<id>/` files;
  a layout accepted outside the gate is named, never hidden.
- The binding row is in `binding.yml` with hint, radius, height, collision and, where allowed, a light; every state
  and broken twin is named to lane W.
- The file uses nothing of Hesper's, MM9's or Xeen's packages: Kore mounts the engine, MM6, MM7 and MM8 only.
- A contact sheet (painting crop beside five views) and the test field's side-by-side sheet are in
  `output/kore/review/P/`.

## 8. Budget and logging

Meshy: 1,900 credits, planned and capped in the inventory's section 7 (props 1,150, items 250, 500 held back).
Log each job in `kore/SPENDING.md` as plan section 4 says; the copied `meshy_job.sh` logs after the download and
into Hesper's file: change both. At 1,520 credits (four fifths) tell the orchestrator before the next job. Jobs go
through `tools/run_creature_meshy.sh` (the wrapper of `tools/creature_meshy.py`), which moves to the backup account
by itself and keeps a job with the account that made it. `run_prop.sh` stops at a failed layout without spending.
A master is regenerated once at most, a Smart Topology retried once.

## 9. Your state file

`kore/lanes/P_STATE.md`, with the six parts of rule 20. For this lane:

- **Done:** a table of name, route, wave, measures, sheet, installed, credits. For lanes O and D it gives each
  name's size, collision, light and suggested use.
- **In flight:** each running or paid job with the command that resumes it.
- **Requests:** to T (textures, masters, accepting paint-overs), W (rows, literals, the test field's id), O (shells,
  heights, rebakes), C (the Tiller, the hive), E (the cooker option); and theirs to you.
- **Stand-ins:** every name still a box, and every icon still bound to its `like` item's model.
