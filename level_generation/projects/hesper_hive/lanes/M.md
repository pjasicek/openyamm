# Lane M: props (kit)

## Owns
`level_generation/props/hh_kit_claude/` (one project; `props.json` is the registry: identity, materials, binding height
in units, LOD0 triangle budget, glow colour/strength/pulse, per-prop `uv` and `grade` overrides; `meshy/<prop>/references_hd/`
Codex masters and the uploads; `meshy/meshy/<job>/` Meshy downloads; `work/<prop>/` blends, logs, maps;
`export/<prop>.glb` finished exports; `review/` strips; README.md the route). Meshy workspace
`level_generation/props/hh_kit_claude/meshy` (identity `hesper:hh-kit`, credit limit 1500, local lease in its ignored work directory).

## Bindings

- The [world binding fragment](../../../props/hh_kit_claude/binding.yml) supplies sizes, light sources, indoor
  and outdoor decoration rows and the stationary spawning pod. Models use 80 game units per metre, an origin
  at the bottom centre and glTF +Z forward.
- The ten pod actors share a two-joint model. The death animation switches from the intact shell to the husk.
  Their individual monster rows drive the permanent purge count.
- The Ward Heart is a destructible crystal above a separate altar. A smashed imp vent changes to its cold
  mesh. The fire bowl and chimney have animated flame cards, and the chimney and crashed hive pod emit smoke.

## 2026-11-24

All 19 Smart Topology meshes have source models, reviewed UVs, original 4K paints and four geometry levels.
Eight large props retain 4K colour and normal maps on desktop. Other kit pieces use the 2K game materials.
The giant spire and crashed pod carry repeating chitin, keratin and rock relief. The Ward cage and keeper's
trophy have a separate dry-bone surface sampled from the original skull master. The native close-ups include
the normal standing distance and grazing views. [Texture audit and captures](../../../../output/hesper_hive/review/model-quality/audit.md)

Atlas use ranges from 65.1% to 77.8%. Cutting the gate ring's arcs raised coverage to
66.8%. The intact pod covers 66.3%, its burst husk 75.4% and the bevelled Ancient weapon locker 77.6%.
The [measurements](../../../props/hh_kit_claude/README.md) and [render sheet](../../../../output/hesper_hive/M/kit-review.jpg)
cover the full kit, including the separate Ward Heart crystal.

The stationary pod's intact and burst forms passed their own silhouette and colour checks at both far distances.
All ten native descriptors share that model. The fire bowl, smoking hive pod, kennels, glass spires, gate and
chimney can be seen in [Cinder Reach](../../../../output/hesper_hive/O/cinder-reach.jpg). The lane spent 355
Meshy credits, recorded in [Spending](../SPENDING.md).

## Previous checkpoint (2026-11-23)
- 19 Codex HD masters done (5 views each, all reviewed on contact sheets: faithful to the kit sheet and paintings).
  Note: `hh_glass_shards` came out dark red-violet, so `props.json` gives both glass props a `grade` (desaturate,
  darken, glossy roughness) applied in `maps.py`.
- 19 Smart Topology returns downloaded (`meshy/meshy/<prop>_st_v1/`). Clay-checked: gate ring, horn spire, chimney
  (good shapes, fronts right); the other 16 not yet looked at.
- Ward Heart crystal built procedurally: `export/hh_ward_heart.glb` (252/120/56 triangles, red emission 1.6 with
  pulse [0.35, 1.6 s], no texture). Not yet rendered/looked at; script was changed after the build (backface culling),
  so rebuild once: `blender -b --factory-startup --python scripts/build_heart.py` + `link_static_model_lods.py`.
- Layouts (`uv_atlas` defaults, gate atlas >= 65 %, stretch p90 <= 1.5, spread <= 1.3):
  | Prop | LOD0 tris | Atlas | Stretch p90 | Spread | Fragments | Result |
  | --- | --: | --: | --: | --: | --: | --- |
  | hh_crucible_chimney | 8,000 | 71.4 % | 1.28 | 1.18 | 3.9 % | OK, retextured |
  | hh_horn_spire | 8,999 | 66.9 % | 1.18 | 1.12 | 2.1 % | OK, retextured, AO baked |
  | hh_gate_ring | 9,000 | 55.7 % | 1.17 | 1.10 | 0.3 % | FAIL (thin curved arcs pack badly); set aside in `work/hh_gate_ring/layout_v0/`, `props.json` uv `partuv_threshold: 1.12` for the retry |
  | hh_spawn_pod | 5,999 | 58.1 % | 1.18 | 1.19 | 0.5 % | FAIL; set aside in `work/hh_spawn_pod/layout_v0/`, retry with `partuv_threshold: 1.12` |
  The two failed uploads were never sent to Meshy.
- Nothing installed, no `binding.yml`, no in-game check yet.

## Work in flight
None running. Resume points:
- `hh_crucible_chimney`: retexture downloaded (`meshy/meshy/hh_crucible_chimney_retex_v1/`); run
  `scripts/finish.sh hh_crucible_chimney` (bake -> maps -> export -> finalize -> winding -> measures -> review strip).
- `hh_horn_spire`: retexture downloaded and `work/hh_horn_spire/ao.png` baked; run `scripts/finish.sh hh_horn_spire
  --from maps`.
- Every other prop: `scripts/run_prop.sh <prop>` (prep, gate, retexture 10 credits, finish); or
  `work/pipeline.sh <props...>` (three at a time). gate ring and spawn pod re-prep from scratch with the new `uv` option.
- `finish.sh`/`maps.py`/`blend_stage.py`/`finalize.py` are written but **not yet exercised end to end**: expect a fix or
  two on the first run (check the review strip and `work/<p>/quality.json`).

## Next (ordered)
1. Finish chimney and spire; look at the strips; fix the stage scripts if needed.
2. Gate ring and spawn pod re-layout (if still < 65 %: try `cut_closed`/lower threshold, else accept >= 55 % per the
   modelling guidelines and note it), then the other 15 props through `run_prop.sh`.
3. Spawn pod actor (`build_pod_actor.py`, hide-collapsed, actor LODs); imp vent dead variant; flame cards on the fire
   bowl (and sparks/smoke on the chimney); rebuild + look at the Ward Heart.
4. `binding.yml` (rows: name, hint, radius, height, light radius/colour for the fire bowl, chimney, vent, heart, gate
   ring; model bindings with height, z_offset, lod_pixels, yaw); install all into the root; in-game captures.
5. README measures table and spending table.

## Requests
- W: a stationary monster row for `hh_spawn_pod` (H-5); merge `binding.yml` once it exists; decoration numbers.
- D: D05 places `hh_ward_cage` + `hh_ward_heart` (heart as the destructible); D01 vents use `hh_imp_vent`.
- O: landmarks `hh_horn_spire`, `hh_crashed_pod`, `hh_gate_ring`, glass spires, palisade, kennels; tell M any
  further props O needs.

## Spending (lane M, also in SPENDING.md)
115 of 1500 credits: 19 x Smart Topology 5 = 95, 2 x retexture 10 = 20 (chimney, spire). Remaining plan: 17 more
retextures (170) + possible retries.

## Log
- 2026-11-23: project, registry, briefs, Meshy lease; 19 masters; 19 ST jobs; heart built; 4 layouts (2 pass, 2 fail);
  2 retextures; paused by the orchestrator before any finish step completed.
