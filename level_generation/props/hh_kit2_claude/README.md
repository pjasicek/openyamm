# Hesper map-1 props (lane K6)

Props and dressing for Kreegfall, the first map of the Hesper rework (`level_generation/projects/hesper_hive/`,
MAP1_PLAN.md lane K6; lane record `lanes/K6.md`). Architecture is never made here. The route is the slice-1 kit's
(`../hh_kit_claude/README.md`): its scripts are copied into `scripts/` and read this project's `props.json`.
Bindings are proposals in `binding.yml` for lane K10.

## Route (every Meshy part)

1. `scripts/kit.py master <part>` writes the Codex brief from a concept crop (`props.json`: `crop`, `concept_extra`,
   `identity`, `materials`, `brief_extra`); `kit.py codex <part>` makes the five HD views (`scripts/masters.sh` runs
   six at once through `codex_slot.sh`).
2. `scripts/st.sh <part>...`: Meshy Smart Topology from the three-quarter view, 5 credits (`scripts/meshy_job.sh`
   logs every job in the hive's `SPENDING.md` as lane K6).
3. `scripts/run_prop.sh <part>`: `prep_uv.py` (scale to `height` at 80 units per metre, origin bottom centre,
   PartUV charts, seam pass, Sparrow packing) -> the layout gate (`texture_quality.py`: atlas >= 65 %, stretch p90
   <= 1.5, spread <= 1.3, fragments <= 3 %) -> 4K PBR paint on the locked UVs, 10 credits -> `finish.sh` (AO bake,
   `maps.py` grade and emission, gutter fill last, LODs 0.5/0.25/0.12, winding check, measures, review strip).
   A layout that fails the gate is set aside unpainted (`scripts/relayout.sh`, `work/<part>/layout_v0_<n>/`).
4. Built parts (below), then `tools/install_model.py export/<model>.glb --world hesper --root output/hesper_hive/root`.

Blender jobs take a hive slot (`../../projects/hesper_hive/tools/slot.sh 16`).

## Built parts

- **Ichor** (`scripts/build_ichor.py surface <prop>`): the well, fount and pool keep the Meshy body (its dark fill
  stays underneath). A separate ichor sheet stands 4 cm under the top of the basin wall (the highest cut of the mesh
  whose ring round the centre is nearly the widest; the well's level, 1.0 m, is set in `props.json`
  `ichor_level_m`), outlined by that ring and tucked 3 cm under the wall. Over the fount's sloping skirt the sheet is
  draped as a film 2.5 cm above the surface, up to 35 cm above the pool. The fount gets three falling streams from
  its spout mouths (found as the points standing furthest out of the cone's profile on the front half); the well a
  hanging drop under the fang. Every LOD mesh gets its own coarser ichor parts. The ichor primitives carry nine
  `KHR_materials_variants` colours (red, crimson, orange, yellow, green, blue, violet, white, black; the well's default
  is crimson, the fount's orange, the pool's black) on one neutral 512² texture
  set (`scripts/ichor_textures.py`): the colour lives in the material factors only; the sheet scrolls slowly
  (`openyamm_uv_scroll`) and pulses, the streams run downward.
- **Cask membranes** (`build_ichor.py cask`): overlays in the cask body's asset space for the decoration's state
  (`decoration_overlays.yml`): a faceted, veined membrane dome per stat colour (`hh_ichor_cask_full_<colour>.glb`,
  144 triangles, emission 1.5 with a gentle pulse) and the torn, dried membrane after drinking
  (`hh_ichor_cask_split.glb`, eight petals peeled outward, double-sided).
- **Chests** (`scripts/finish_chest.sh <chest>`): the Breach Cache method (`../hh_kit_claude/BREACH_CACHE.md`) made
  general in `build_chest.py` (settings in `CHESTS`: seam height, lining depths, rim colour, swing): the finished
  closed shell is cut at its seam (a hollow Meshy shell is closed over its outline), the liner's inside is fitted into
  the body and, turned over, into the lid, a flat rim closes the cut, each part gets its own PartUV atlas with both
  4K paints and their emission transferred onto it (`chest_atlas.py`, `chest_lods.py`, `chest_paint.py`), few-triangle
  specks closed inside out are turned outward (`fix_winding.py`), and the lid gets 0.9 s `open`/`close` clips about
  its rear seam edge. The War Coffer's own liner came back as a solid box with a 5 cm recess, so it borrows the
  Gizzard's deep flesh bowl (`liner` in `CHESTS`).
- **Burnt tent**: Codex repainted the five tent views burnt (same silhouettes); a second 4K paint on the tent's
  locked UVs gives `hh_brood_tent_burnt.glb` (same mesh).
- **Meteor**: `scripts/meteor_glow.py` turns the paint's crack network into hot orange cracks and the emission mask
  (Meshy painted the cracks pale); `scripts/orient_projectile.py` points the long axis along +Z, blunt end forward,
  origin at the centre.
- **Chitin regrade** (`scripts/chitin_grade.py <prop>`, orchestrator review 2026-11-25): Meshy painted the chitin of
  the cask, the War Coffer, the Gizzard's lid and the fount's spire saturated red. On the existing paint (no new
  Meshy job), texels in the chitin region (`props.json` `chitin`: cask all; Gizzard shell above 0.53 m; coffer all but
  the faces turned to ±X, which stay flesh as in the concept; fount above 1.0 m within 1.6 m of the axis) are remapped
  by their own luminance onto near-black purple (median sRGB 48-50, 28-29, 53-55), plum only on the brightest
  edges; ivory bone and the thin bright red seams between plates are kept. The untouched paint is kept as
  `maps/basecolor_paint.png`; the chests take the regraded shell through `chest_paint.py`.
- The ichor is dark where it does not glow (base factor 0.22 of its colour, roughness 0.45) so its glow, not a lit
  pale surface, carries the colour (emission 2.4, streams 2.8). The runtime copies keep the emissive texture, factor,
  strength, repeat sampler and scroll/pulse extras after the cook.
- The tent, fount and well keep their 4K colour and normal paint (`surface_pixels: 4096`; the
  `assets_source/worlds/hesper/models/<prop>.cook.yml` recipes keep 4096² on desktop, 2048²/1024² on Android).

## Measures

Base-colour atlas of LOD0 (`texture_quality.py`), texels per metre at the median. Targets: atlas >= 65 %,
stretch p90 <= 1.5, spread <= 1.3, fragments <= 3 %.

| Model | Triangles LOD0/1/2/3 | Colour | Atlas | Stretch p90 | Spread | Fragments | Texels/m |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| hh_ichor_cask (body) | 3999/1999/998/451 | 2048 | 75.1% | 1.17 | 1.11 | 0.2% | 698 |
| hh_ichor_well | 9540/4826/2367/1133 (ichor incl.) | 4096 | 64.9% | 1.12 | 1.13 | 0.2% | 275 |
| hh_hive_fount | 11689/5832/3027/1560 (ichor incl.) | 4096 | 75.2% | 1.18 | 1.15 | 0.0% | 283 |
| hh_ichor_pool | 6211/3144/1610/812 (ichor incl.) | 2048 | 79.0% | 1.19 | 1.09 | 0.0% | 369 |
| hh_hoard_gizzard / _lid | 6037/3018/1508/722, 4847/2412/1158/525 | 2048 | 73.0% / 71.6% | 1.18 / 1.29 | 1.11 / 1.14 | 2.3% / 5.0% | 613 / 529 |
| hh_war_coffer / _lid | 5472/2732/1353/641, 5716/2854/1423/680 | 2048 | 70.9% / 73.7% | 1.22 / 1.20 | 1.11 / 1.10 | 3.2% / 2.1% | 478 / 561 |
| hh_brood_tent (and _burnt) | 8999/4498/2249/1079 | 4096 | 72.9% | 1.15 | 1.11 | 0.0% | 159 |
| hh_meteor_rock | 2499/1249/623/299 | 2048 | 71.5% | 1.27 | 1.30 | 0.0% | 817 |
| hh_star_iron | 1199/599/299/143 | 2048 | 65.9% | 1.23 | 1.11 | 0.0% | 4524 |

Accepted outside the scripted gate: the well's layout at 64.9 % (four layouts tried: 64.4, 64.4, 64.2, 64.9; its
long thin ribs pack like the slice-1 gate ring), and the chest lids' fragment share (the Gizzard lid 5.0 %: teeth
and chitin specks; the gate counts a whole part's surface). Render sheet: `../../../output/hesper_hive/K6/k6-props.jpg`
(`scripts/sheet.py`); per-prop strips in `review/`. Before/after of the chitin regrade and the ichor, with game-like
renders (dark night, emission, no film curve; `views.py` with `VIEWS_GAME=1`):
`../../../output/hesper_hive/K6/k6-fixes-before-after.jpg` (`scripts/sheet_compare.py`).

## Spending

Eleven Smart Topology jobs (55 credits) and twelve 4K paints (120): 175 Meshy credits, all logged as lane K6 in
`../../projects/hesper_hive/SPENDING.md`. The coffer's liner paint (10) ended unused.
