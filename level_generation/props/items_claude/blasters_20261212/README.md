# Solo blasters

The first-person pistol already has four Meshy paints at 2K with normals and emissive cells. The ground items use
1K textures. `models.py` builds the rifle, shotgun and cannon from the pistol's source mesh, reusing its UV islands
and all four material sets. The cooked models share the pistol's existing textures. Each model has a single mesh
and material. There is no distance LOD because these attachments stay close to the camera.

Run `python3 models.py` here to produce the fifteen GLBs under `work/`. For each export run
`level_generation/decorations/mm8_3d/animated/scripts/check_winding.py` and install with
`python3 tools/install_model.py --view-model <export.glb>` from the repository root.
The unsuffixed template is tier 2. The item icon chooses the model in `held.yml` and `held_tiers.yml`.
MAW's I–V item names do not override the ordinary four skin tiers.

`bake.py <spin.glb> <spin.textkeys.json> <arms.glb> <arms.textkeys.json>` runs after Whirlwind in the full arm
rebake. It borrows the crossbow arm solver and walk cycles. The right hand carries the model, and the long
models share a left hand target until a cast frees that hand. The bake checks wrist reach on every frame.
Keep the new keys beside the cooked arms. The full rebake and the human Whirlwind install both include this step.

For an in-game check in solo, use `viewmodel equip 866 0 0` for the pistol, 867 for the rifle, 2201 for the
shotgun or 11202 for the Hesper cannon. `viewmodel trace on` prints the clip and release on Attack.
`viewmodel tier 1` through `viewmodel tier 4` preview each finish. `viewmodel tier auto` restores item selection.
`viewmodel pose rifleattack 0.1` shows the release and `viewmodel pose off` resumes playback.

The `muzzle` triples in `held_tiers.yml` mark the emitter in the exported template's local axes, after the
10° lift. Update them when changing the geometry. The rifle's marker sits between the forks. Each pellet of
the shotgun starts at the centre of its cluster. The live attack captures use the marker at release.
