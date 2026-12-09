# MM6 New Sorpigal villager

On December 3 the user chose the original installed model for all three tiers, `PeasantF1 A`, `PeasantF1 B` and `Peasantf1 C` (595–597). This project archives the rejected remake and its private review build.

[Compare the models](review/viewer/) · [Face close-up](review/viewer/?view=head%20close-up&role=standing) · [New Sorpigal](review/outside/tiers.png) · [Indoors](review/inside/tiers.png) · [Original MM6 sprites](../new_sorpigal_3d_stage1_20261006/pfem/source/generation_inputs/native_variants.png)

## Appearance and motion

The native sprites establish the square neckline, short puffed sleeves, narrow belt, twin coloured bands, strapped shoes, chestnut hair gathered at the nape and a thin forehead band. The green, brown and teal variants use the original palette ramps. The [full-body study](references_hd/new_three_quarter.png), [turnaround](references_hd/turnaround.png) and [portrait study](references_hd/head.png) interpret facial detail below the sprite resolution.

Meshy produced a fresh sculpt and 4K colour, normal and roughness maps. A mesh inspection found six digit tips on each generated hand. The new sleeves receive the previous model’s fitted five-digit forearms and hands under their cuffs. Their geometry, bind positions and finger weights carry over. The final body was repainted after that replacement. The face has its own UV set with the portrait registered to the eyes, nose, lips and jaw. Two distant texture sets were baked from the finished surface.

The MM6-fitted MM9 rig supplies the stance, gaits, gestures, recoil and fall. A raised shin poked through the original trial skirt during walking. The final fit trims the concealed calves and brings the back hem to ground contact in the corpse pose. [Rig and clip comparison](review/rig-and-bindings.json) · [Robe motion check](review/robe.json) · [Hands and forearms](review/arms.json) · [Floor samples](review/floor.json)

## Outputs

- [Animated GLB](export/mm6_pfem.glb) with three dress variants and four colour and shadow levels.
- [Editable Blender model](export/mm6_pfem.blend) with the textured near mesh, skeleton and animations. The source GLB and project scripts carry the game-specific material ramps and distant meshes.
- [Desktop cook receipt](review/cook.json), [New Sorpigal regression](review/mm6_pfem_actor_models_bind_town_peasants.log), [all actor bindings](review/mm6_mm7_mm8_actor_models_build_every_binding.log) and [production record](creature_3d_progress.json).
