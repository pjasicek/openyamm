# Hesper Ashkites

Glassfall's eleven native scavengers use the four-wing Hesper model approved in `hes_kite_codex/`.
The five shape and appearance masters, joint transforms, flight-leg revision, four LODs, eight clips and three
tier skins come from that project. The new 12,328-triangle PartUV layout has 72.6% coverage, 0.7% fragmented
surface and a p90 stretch of 1.18. The four-view 4K Meshy retexture uses the same chart layout.

The approved source GLB is frozen under `work/before_texpass/`. `tp_dump.py` and `tp_uv.py out=uv_v1` created the
layout. The body and wings retain the original rig and region ramps. `tp_bake_ao.py`, `tp_compose.py` and
`tp_apply.py` carry the paint to the runtime LODs. The spending receipt is in `creature_3d_progress.json`.

`binding.yml` assigns the three sizes and their socket gear to `HH Ashkite A/B/C`. All nine source models are installed. The viewer exercises all 24 skin/clip combinations and displays the Matriarch’s eight spurs, quills and tail gear. [Browser poses](review/shots/) show the flight and sting on the newly painted wings. The calibrated model envelopes use 154/127, 200/165 and 297/202 native units for height/radius.

All three variants were summoned separately in New Sorpigal and Agar’s laboratory. The [six native captures](review/ingame/) use their actual monster IDs, skins, sockets and world lighting. The proof record includes the source-model hashes, clip count and screenshot paths.

## Four-wing flight

All three tiers use the original Hesper `Fly` and `Run` clips, with stride lengths of 2.5 m and 2.8 m. The eight installed clips match the pre-review body. [Installed clip comparison](../../../output/hesper_hive/review/motion-selection/clip-hashes.log)

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
