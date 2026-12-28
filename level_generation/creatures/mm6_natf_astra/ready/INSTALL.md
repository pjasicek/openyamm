# Install list, mm6_natf cannibal woman warrior (not installed)

All commands from the repository root. Nothing here has been installed or committed.

1. Back up into `level_generation/creatures/mm6_natf_astra/work/before_install/`: `mm6_natf.glb`, `mm6_natf_blade.glb` and `mm6_natf_shield.glb` from `assets_source/worlds/mm6/models/`, and `assets_dev/worlds/mm6/models/actors.yml`.
2. Check the files: `cd level_generation/creatures/mm6_natf_astra/ready && sha256sum -c sha256.txt`
   - `mm6_natf.glb` `3cbfe09f85393586d83edbb2094f55830efecae5faa21c7b2b77b169cd203252`: 12,000 / 3,989 / 1,600 / 900 triangles, shadows 1,195 / 996 / 594 / 348
   - `mm6_natf_blade_astra.glb` `dd7c8f9024990a7fa996b2718e56c5983790b244440e81e795d46afa53e14db4`: 740 / 370 / 184 / 84 triangles, shadows 370 / 370 / 184 / 84
   - `mm6_natf_shield_astra.glb` `530880f06bff3528047a09b025e7264b383487ae1a36d62ecc354563271656ea`: 1,647 / 804 / 398 / 192 triangles, shadows 804 / 804 / 398 / 192
   - `actors_rows.patch` `c4822949a647af18df77421ad06c611c5d04c35809497496b309c9df02d173f2`
3. The two held things first (new files; the old ones stay until nothing names them):
   `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm6_natf_astra/ready/mm6_natf_blade_astra.glb --world mm6`
   `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm6_natf_astra/ready/mm6_natf_shield_astra.glb --world mm6`
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm6_natf_astra/ready/mm6_natf.glb --world mm6` (replaces the old model)
5. Right after it the three rows `PeasantF4 A`, `B`, `C`: strides 1.48 / 2.65 / 3.41 and the new blade and shield. Without them her feet slide: her steps are shorter than before. `assets_dev` files are hard links, so patch a copy and rename it over the old one:
   `cp assets_dev/worlds/mm6/models/actors.yml level_generation/creatures/mm6_natf_astra/work/tmp/actors_new.yml && patch level_generation/creatures/mm6_natf_astra/work/tmp/actors_new.yml level_generation/creatures/mm6_natf_astra/ready/actors_rows.patch`, look at the difference, copy it to a temporary name beside `actors.yml`, rename.
   If another install changed these rows meanwhile and the patch does not fit, run `scripts/release.py` again (it reads the live file).
6. No regression case needs new numbers: `mm6_peasant_f4_actor_model_tiers_share_the_native_height` checks heights only and passed on the candidate.
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game.

The rows bind `Walk2`, `Jog` and `Sprint`. The clips `Walking` and `Running` are slower copies that nothing binds; do not bind them (tier C would chase at 1.57 times their speed, outside the gait window). Look nodes, root `B_Spine`, nodes `ForearmBlade` and `LeafShield`, skins `natf_a` to `natf_c`, scale, hit .543 s and cast .43 s are unchanged.

Way back: `tools/install_model.py` on the saved source GLBs and the three old rows from the saved `actors.yml`. Do not copy the runtime file back: a game build deletes the old cooked textures.

Remaining flaws: `HANDOFF.md`, "Remaining flaws".
