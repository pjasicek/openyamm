superseded: Imp becomes N (user, 2026-12-10); this T candidate is kept for reference.

# rob_imp: Rise of Baa Imp (679), T route (lane L8)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status: **candidate, not installed** (T pilot, 2026-12-10).
Shown in the composite viewer `rise_of_baa/viewer/index.html#imp`.

## Base

- Installed source `assets_source/worlds/mm6/models/mm6_wdm.glb` (MM6 flying demon), sha256
  `068a04b32548bbf65afd70b837bf27e46b762cb3fb7e557079fb1ddd3c1d89df`, the export of `mm6_wdm_lodrepair_claude`.
- Cooked runtime copy `assets_dev/worlds/mm6/models/mm6_wdm.glb`, sha256
  `ea8caf5ecce168d4c9bc299edd839f97ce149ad5ae537c27aaf562931d26268d` (differs by design: the cook).
- Read only; nothing of the base, its projects or `assets_dev` was changed.

## Maestro

`rise_of_baa/native/xm1076/` (one set, one tier). Colours = the region's mean in stand frame a, view 0, × 1.3
(`../rob_rat_claude/scripts/maestro_colours.py`): body #4f170c → #671e0f, wings #50180d/#3c130a → #621d0f, head/horns
#522716 → #6b321d, eyes #776a21 → brightened #c8b432.

## Build (`scripts/build.sh`)

1. `xeen_tiers.py` base → `work/build/1_tiers.glb` with `spec_imp.json`: skin `rob_imp_a` from `wdm_c`, region 0 (the
   whole skin) mid #671e0f.
2. `scripts/dedupe_textures.py`: mm6_wdm's body and head-set materials share their images through separate texture
   indices; add_region.py groups by texture index and would classify the shared mask twice. Merged to one texture per
   image + sampler.
3. `add_region.py` three times (D-10 body regions; the base masked only the skin):
   channel 1 `body_imp_membrane.json` (dark grey wing membranes, struts and belly plate → #621d0f),
   channel 2 `body_imp_bone.json` (cream horns, spikes, claws; teeth kept cream by a mouth box → #6b321d, contrast 0.8),
   channel 3 `body_imp_eyes.json` (cyan eyes → #c8b432; drawn last, over the skin channel).
4. Output `export/rob_imp.glb`. Skins `wdm_a/b/c` stay in the copy (as the Xeen copies keep their source skins); only
   `rob_imp_a` is bound.

## Numbers and gates (2026-12-10)

- LOD0 8,846 triangles (unchanged), LODs 1-3 and shadow meshes unchanged; regions cover 99 % of the front silhouette
  (`rise_of_baa/scripts/front_coverage.py`).
- `check_winding.py`: 0 inverted closed parts.
- `rise_of_baa/scripts/clips_unchanged.py` vs the base: 6 clips, 610 channels, skin and 12 primitives byte-identical.
- Burn map (`openyamm_burn_map`) kept on every `rob_imp_a` material.
- Viewer: `review/viewer/` (built by `rise_of_baa/scripts/rob_review_viewer.py imp`), `check_viewer.mjs` exit 0.
- Shots read: `review/shots/` (`scripts/shots.sh`), sheet `review/shots_sheet_a.png`; Maestro comparison
  `review/tiers_vs_maestro.png` (`rise_of_baa/scripts/tiers_vs_maestro.py imp 0=standing_front 1=standing_quarter
  2=standing_right`).

## Open

- Shape: the base is tall and slender with no tail; Maestro's Imp is squat with a long tail. Colours match; the tail
  would be a V change (user's call, composite viewer decision `imp_shape`).
- Standing and Walk both play the base's Flight loop (the base has no ground idle or walk).
- Forearm and shoulder bone spikes stay (recoloured); Maestro's Imp has none.
- Draft binding (`rise_of_baa/bindings_draft.yml`) only after "install rob_imp": take DemonFly A's binding (sockets,
  events, burn death in red), skin `rob_imp_a`, height and radius from MonList via `info.json`.
