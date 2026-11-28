# Breach Cache

The Ancient cargo capsule has a red Kreegan growth over its pale alloy shell. Five glass sections share a single recessed cyan rail. The hatch opens 93 degrees about its rear edge, exposing a pressed steel cargo well with two transverse ribs. The seated well and the hatch each have their own painted inner face.

## Rebuild

Run the following from the repository root. The command fits the archived geometry, restores both chosen PartUV layouts, transfers the archived Meshy paint, builds four LODs per part, checks the result and installs the pair in the Hesper review root.

```sh
level_generation/props/hh_kit_claude/scripts/finish_breach_cache.sh
```

The two donor meshes are `export/hh_breach_cache_shell.glb` and `export/hh_breach_cache_liner.glb`. Their production references and generation prompts live in `meshy/hh_breach_cache_{shell,liner}/references_hd/`. Meshy's full-resolution texture returns are under `meshy/meshy/hh_breach_cache_{shell,liner}_retex_v1/`, with the kit's graded colour, normal and material maps under `work/hh_breach_cache_{shell,liner}/maps/`. The archived fitted layouts in `source/hh_breach_cache*_partuv_v1.npz` are keyed to the surface, UV and normal data they were made for.

The exterior and the open liner each used one 5-credit Smart Topology job and one 10-credit 4K PBR paint job. Both fitted runtime parts use a separate 2048² colour atlas with 1024² normal and material maps. The body also carries a 1024² native emission mask on the glass. Paint transfer uses both tangent bases, then fills the final atlas gutters. [Job IDs, bounds and quality measurements](review/hh_breach_cache_production.json)

## Map use

Bind the stationary `hh_breach_cache.glb` at a body height of 47.25 game units. Its assembled height with `hh_breach_cache_lid.glb` is 100 units. The lid shares the body's origin, with the light facing glTF +Z and the hinge at glTF (0, 0.59, −0.451835) metres. Both `open` and `close` take 0.82 seconds. [Animated decoration bindings](../../../devdocs/ANIMATED_DECORATIONS.md)

The shipped body and hatch occupy 76.9% and 77.5% of their respective atlases. Median density is 462 and 532 texels per metre. The complete chest uses 8,280, 4,139, 2,069 and 992 triangles across its four LODs. [Closed](review/hh_breach_cache_closed.png) · [Open](review/hh_breach_cache_open.png) · [Selected concept](../../projects/hesper_hive/concept/kreegan-chests-claude/breach_cache.png)
